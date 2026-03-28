"""Views for posts app."""

from django.conf import settings
from django.db import models
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import IsNotBanned

from .models import Post, PostEdit, PostReaction, PostReport
from .serializers import (
    PostCreateSerializer,
    PostEditSerializer,
    PostReactionSerializer,
    PostReportSerializer,
    PostSerializer,
    PostUpdateSerializer,
)


class PostViewSet(viewsets.ModelViewSet):
    """ViewSet for posts (replies) within threads."""

    def get_queryset(self):
        qs = (
            Post.objects.select_related("author", "author__profile", "thread")
            .prefetch_related("replies")
            .filter(is_hidden=False)
        )
        thread_id = self.request.query_params.get("thread")
        if thread_id:
            qs = qs.filter(thread_id=thread_id)

        parent_only = self.request.query_params.get("parent_only")
        if parent_only == "true":
            qs = qs.filter(parent__isnull=True)

        return qs

    def get_serializer_class(self):
        if self.action == "create":
            return PostCreateSerializer
        if self.action in ("update", "partial_update"):
            return PostUpdateSerializer
        return PostSerializer

    def get_permissions(self):
        if self.action in ("create",):
            return [permissions.IsAuthenticated(), IsNotBanned()]
        if self.action in ("update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        post = serializer.save(
            author=self.request.user,
            ip_address=self.request.META.get("REMOTE_ADDR"),
        )
        # Update thread reply count and last reply info
        thread = post.thread
        thread.reply_count = thread.posts.filter(is_hidden=False).count()
        thread.last_reply_at = timezone.now()
        thread.last_reply_by = self.request.user
        thread.save(update_fields=["reply_count", "last_reply_at", "last_reply_by"])

        # Update user post count
        profile = self.request.user.profile
        profile.posts_count = models.F("posts_count") + 1
        profile.save(update_fields=["posts_count"])

    def perform_update(self, serializer):
        post = self.get_object()
        if post.author != self.request.user and not (
            self.request.user.is_moderator or self.request.user.is_staff
        ):
            self.permission_denied(self.request)

        # Save edit history
        PostEdit.objects.create(
            post=post,
            edited_by=self.request.user,
            previous_content=post.content,
            edit_reason=serializer.validated_data.get("edit_reason", ""),
        )

        serializer.save(edit_count=models.F("edit_count") + 1)

    def perform_destroy(self, instance):
        if instance.author != self.request.user and not (
            self.request.user.is_moderator or self.request.user.is_staff
        ):
            self.permission_denied(self.request)
        instance.is_hidden = True
        instance.save(update_fields=["is_hidden"])

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated, IsNotBanned])
    def react(self, request, pk=None):
        """Add or change a reaction (upvote/downvote) on a post."""
        post = self.get_object()

        if post.author == request.user:
            return Response(
                {"error": "You cannot vote on your own post."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = PostReactionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reaction_type = serializer.validated_data["reaction_type"]

        # Check karma requirement for downvoting
        if reaction_type == PostReaction.ReactionType.DOWNVOTE:
            min_karma = settings.FORUMX.get("MIN_KARMA_TO_DOWNVOTE", 50)
            if hasattr(request.user, "profile") and request.user.profile.karma < min_karma:
                return Response(
                    {"error": f"You need at least {min_karma} karma to downvote."},
                    status=status.HTTP_403_FORBIDDEN,
                )

        existing = PostReaction.objects.filter(post=post, user=request.user).first()

        if existing:
            if existing.reaction_type == reaction_type:
                # Remove reaction
                self._adjust_vote_counts(post, existing.reaction_type, remove=True)
                existing.delete()
                return Response({"reaction": None})
            else:
                # Switch reaction
                self._adjust_vote_counts(post, existing.reaction_type, remove=True)
                existing.reaction_type = reaction_type
                existing.save()
                self._adjust_vote_counts(post, reaction_type, remove=False)
                return Response({"reaction": reaction_type})
        else:
            PostReaction.objects.create(
                post=post, user=request.user, reaction_type=reaction_type
            )
            self._adjust_vote_counts(post, reaction_type, remove=False)
            return Response(
                {"reaction": reaction_type}, status=status.HTTP_201_CREATED
            )

    def _adjust_vote_counts(self, post, reaction_type, remove=False):
        """Adjust vote counts on a post."""
        delta = -1 if remove else 1
        if reaction_type == PostReaction.ReactionType.UPVOTE:
            Post.objects.filter(pk=post.pk).update(
                upvote_count=models.F("upvote_count") + delta
            )
        else:
            Post.objects.filter(pk=post.pk).update(
                downvote_count=models.F("downvote_count") + delta
            )
        post.refresh_from_db()
        post.update_score()

    @action(detail=True, methods=["get"])
    def edit_history(self, request, pk=None):
        """Get the edit history for a post."""
        post = self.get_object()
        edits = PostEdit.objects.filter(post=post).select_related("edited_by")
        serializer = PostEditSerializer(edits, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def report(self, request, pk=None):
        """Report a post for moderation."""
        post = self.get_object()
        data = {**request.data, "post": post.pk}
        serializer = PostReportSerializer(
            data=data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(reporter=request.user)

        # Auto-hide if too many reports
        report_count = PostReport.objects.filter(
            post=post, status=PostReport.ReportStatus.PENDING
        ).count()
        max_reports = settings.FORUMX.get("MAX_REPORTS_AUTO_HIDE", 5)
        if report_count >= max_reports:
            post.is_hidden = True
            post.save(update_fields=["is_hidden"])

        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[permissions.IsAuthenticated],
    )
    def best_answer(self, request, pk=None):
        """Mark or unmark a post as the best answer (thread author only)."""
        post = self.get_object()
        thread = post.thread

        if thread.author != request.user:
            return Response(
                {"error": "Only the thread author can mark the best answer."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Unmark any existing best answer
        Post.objects.filter(thread=thread, is_best_answer=True).update(
            is_best_answer=False
        )

        if not post.is_best_answer:
            post.is_best_answer = True
            post.save(update_fields=["is_best_answer"])
            return Response({"is_best_answer": True})

        return Response({"is_best_answer": False})
