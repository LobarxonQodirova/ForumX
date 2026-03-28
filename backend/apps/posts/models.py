"""Models for posts app: Post, PostEdit, PostReaction, PostReport."""

from django.conf import settings
from django.db import models


class Post(models.Model):
    """A reply/post within a thread."""

    thread = models.ForeignKey(
        "threads.Thread",
        on_delete=models.CASCADE,
        related_name="posts",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="replies",
        help_text="Parent post for nested replies.",
    )
    content = models.TextField()
    content_html = models.TextField(blank=True, help_text="Rendered HTML content.")
    is_best_answer = models.BooleanField(default=False)
    is_hidden = models.BooleanField(default=False)
    upvote_count = models.PositiveIntegerField(default=0)
    downvote_count = models.PositiveIntegerField(default=0)
    score = models.IntegerField(default=0, db_index=True)
    edit_count = models.PositiveIntegerField(default=0)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "posts_post"
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["thread", "created_at"]),
        ]

    def __str__(self):
        return f"Post by {self.author.username} in '{self.thread.title[:40]}'"

    def update_score(self):
        """Recalculate the post score based on votes."""
        self.score = self.upvote_count - self.downvote_count
        self.save(update_fields=["score"])

    @property
    def depth(self):
        """Calculate nesting depth of this post."""
        depth = 0
        current = self
        while current.parent is not None:
            depth += 1
            current = current.parent
        return depth


class PostEdit(models.Model):
    """Records the edit history of a post."""

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="edit_history",
    )
    edited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
    )
    previous_content = models.TextField()
    edit_reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "posts_edit"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Edit #{self.pk} on Post #{self.post.pk}"


class PostReaction(models.Model):
    """User reactions on posts (upvote, downvote)."""

    class ReactionType(models.TextChoices):
        UPVOTE = "upvote", "Upvote"
        DOWNVOTE = "downvote", "Downvote"

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="reactions",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="post_reactions",
    )
    reaction_type = models.CharField(
        max_length=10,
        choices=ReactionType.choices,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "posts_reaction"
        unique_together = ["post", "user"]

    def __str__(self):
        return f"{self.user.username} {self.reaction_type} Post #{self.post.pk}"


class PostReport(models.Model):
    """User reports on posts for moderation review."""

    class ReportReason(models.TextChoices):
        SPAM = "spam", "Spam"
        HARASSMENT = "harassment", "Harassment"
        INAPPROPRIATE = "inappropriate", "Inappropriate Content"
        MISINFORMATION = "misinformation", "Misinformation"
        OFF_TOPIC = "off_topic", "Off Topic"
        OTHER = "other", "Other"

    class ReportStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        REVIEWED = "reviewed", "Reviewed"
        RESOLVED = "resolved", "Resolved"
        DISMISSED = "dismissed", "Dismissed"

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="reports",
    )
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="filed_reports",
    )
    reason = models.CharField(max_length=20, choices=ReportReason.choices)
    description = models.TextField(blank=True, help_text="Additional details.")
    status = models.CharField(
        max_length=10,
        choices=ReportStatus.choices,
        default=ReportStatus.PENDING,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_reports",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    resolution_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "posts_report"
        ordering = ["-created_at"]
        unique_together = ["post", "reporter"]

    def __str__(self):
        return f"Report on Post #{self.post.pk} by {self.reporter.username}"
