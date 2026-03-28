"""Views for forums app."""

from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import IsModeratorOrAdmin

from .models import Forum, ForumCategory, ForumPermission
from .serializers import (
    ForumCategoryListSerializer,
    ForumCategorySerializer,
    ForumCreateSerializer,
    ForumPermissionSerializer,
    ForumSerializer,
)


class ForumCategoryViewSet(viewsets.ModelViewSet):
    """ViewSet for forum categories."""

    queryset = ForumCategory.objects.filter(is_active=True)
    lookup_field = "slug"

    def get_serializer_class(self):
        if self.action == "list":
            return ForumCategoryListSerializer
        return ForumCategorySerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), IsModeratorOrAdmin()]
        return [permissions.AllowAny()]


class ForumViewSet(viewsets.ModelViewSet):
    """ViewSet for forums."""

    queryset = (
        Forum.objects.select_related("category", "last_post_by")
        .prefetch_related("moderators")
        .filter(is_active=True)
    )
    lookup_field = "slug"

    def get_serializer_class(self):
        if self.action == "create":
            return ForumCreateSerializer
        return ForumSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), IsModeratorOrAdmin()]
        return [permissions.AllowAny()]

    @action(detail=True, methods=["get"])
    def stats(self, request, slug=None):
        """Get detailed statistics for a forum."""
        forum = self.get_object()
        from apps.threads.models import Thread

        recent_threads = Thread.objects.filter(
            forum=forum, is_hidden=False
        ).order_by("-created_at")[:5]

        return Response(
            {
                "forum": ForumSerializer(forum).data,
                "total_threads": forum.thread_count,
                "total_posts": forum.post_count,
                "moderators": list(
                    forum.moderators.values_list("username", flat=True)
                ),
                "recent_threads": [
                    {
                        "id": t.id,
                        "title": t.title,
                        "author": t.author.username,
                        "created_at": t.created_at,
                        "reply_count": t.reply_count,
                    }
                    for t in recent_threads
                ],
            }
        )

    @action(
        detail=True,
        methods=["get", "post"],
        permission_classes=[IsModeratorOrAdmin],
    )
    def permissions(self, request, slug=None):
        """View or set forum permissions."""
        forum = self.get_object()

        if request.method == "GET":
            perms = ForumPermission.objects.filter(forum=forum)
            serializer = ForumPermissionSerializer(perms, many=True)
            return Response(serializer.data)

        serializer = ForumPermissionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(forum=forum)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
