"""Views for threads app."""

from django.db import models
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import IsNotBanned

from .models import (
    PollOption,
    PollVote,
    Thread,
    ThreadPoll,
    ThreadSubscription,
    ThreadTag,
)
from .serializers import (
    PollVoteSerializer,
    ThreadCreateSerializer,
    ThreadDetailSerializer,
    ThreadListSerializer,
    ThreadPollSerializer,
    ThreadTagSerializer,
)


class ThreadViewSet(viewsets.ModelViewSet):
    """ViewSet for threads."""

    lookup_field = "slug"

    def get_queryset(self):
        qs = (
            Thread.objects.select_related("author", "author__profile", "forum")
            .prefetch_related("tags")
            .filter(is_hidden=False)
        )
        forum_slug = self.request.query_params.get("forum")
        if forum_slug:
            qs = qs.filter(forum__slug=forum_slug)

        tag_slug = self.request.query_params.get("tag")
        if tag_slug:
            qs = qs.filter(tags__slug=tag_slug)

        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)

        ordering = self.request.query_params.get("ordering", "-created_at")
        allowed_orderings = [
            "created_at",
            "-created_at",
            "score",
            "-score",
            "reply_count",
            "-reply_count",
            "view_count",
            "-view_count",
        ]
        if ordering in allowed_orderings:
            qs = qs.order_by("-is_pinned", ordering)

        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return ThreadListSerializer
        if self.action == "create":
            return ThreadCreateSerializer
        return ThreadDetailSerializer

    def get_permissions(self):
        if self.action in ("create",):
            return [permissions.IsAuthenticated(), IsNotBanned()]
        if self.action in ("update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.increment_view_count()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def perform_destroy(self, instance):
        """Soft-delete by hiding instead of removing."""
        if instance.author == self.request.user or self.request.user.is_moderator or self.request.user.is_staff:
            instance.is_hidden = True
            instance.save(update_fields=["is_hidden"])
        else:
            self.permission_denied(self.request)

    @action(detail=False, methods=["get"])
    def trending(self, request):
        """Get trending threads."""
        limit = min(int(request.query_params.get("limit", 20)), 50)
        threads = (
            Thread.objects.select_related("author", "forum")
            .prefetch_related("tags")
            .filter(
                is_hidden=False,
                status=Thread.ThreadStatus.OPEN,
                created_at__gte=timezone.now() - timezone.timedelta(hours=48),
            )
            .order_by("-trending_score")[:limit]
        )
        serializer = ThreadListSerializer(threads, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def subscribe(self, request, slug=None):
        """Toggle subscription to a thread."""
        thread = self.get_object()
        subscription, created = ThreadSubscription.objects.get_or_create(
            user=request.user, thread=thread
        )
        if not created:
            subscription.delete()
            return Response({"subscribed": False})
        return Response({"subscribed": True}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated, IsNotBanned])
    def vote_poll(self, request, slug=None):
        """Vote on a thread's poll."""
        thread = self.get_object()
        try:
            poll = thread.poll
        except ThreadPoll.DoesNotExist:
            return Response(
                {"error": "This thread does not have a poll."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if not poll.is_open:
            return Response(
                {"error": "This poll is closed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = PollVoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        option_ids = serializer.validated_data["option_ids"]

        if not poll.allow_multiple and len(option_ids) > 1:
            return Response(
                {"error": "This poll only allows a single vote."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        existing_votes = PollVote.objects.filter(
            user=request.user,
            option__poll=poll,
        )
        if existing_votes.exists():
            return Response(
                {"error": "You have already voted on this poll."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        options = PollOption.objects.filter(poll=poll, pk__in=option_ids)
        if options.count() != len(option_ids):
            return Response(
                {"error": "Invalid option IDs."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        for option in options:
            PollVote.objects.create(user=request.user, option=option)
            PollOption.objects.filter(pk=option.pk).update(
                vote_count=models.F("vote_count") + 1
            )

        ThreadPoll.objects.filter(pk=poll.pk).update(
            total_votes=models.F("total_votes") + 1
        )

        poll.refresh_from_db()
        return Response(ThreadPollSerializer(poll).data)

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[permissions.IsAuthenticated],
    )
    def pin(self, request, slug=None):
        """Toggle pin status (moderator/admin only)."""
        if not (request.user.is_moderator or request.user.is_staff):
            return Response(status=status.HTTP_403_FORBIDDEN)
        thread = self.get_object()
        thread.is_pinned = not thread.is_pinned
        thread.save(update_fields=["is_pinned"])
        return Response({"is_pinned": thread.is_pinned})

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[permissions.IsAuthenticated],
    )
    def close(self, request, slug=None):
        """Close or reopen a thread (owner/moderator/admin)."""
        thread = self.get_object()
        if not (
            thread.author == request.user
            or request.user.is_moderator
            or request.user.is_staff
        ):
            return Response(status=status.HTTP_403_FORBIDDEN)

        if thread.status == Thread.ThreadStatus.OPEN:
            thread.status = Thread.ThreadStatus.CLOSED
        else:
            thread.status = Thread.ThreadStatus.OPEN
        thread.save(update_fields=["status"])
        return Response({"status": thread.status})


class ThreadTagViewSet(viewsets.ModelViewSet):
    """ViewSet for thread tags."""

    queryset = ThreadTag.objects.all()
    serializer_class = ThreadTagSerializer
    lookup_field = "slug"

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
