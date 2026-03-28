"""Models for moderation app: ModerationAction, Ban, Warning, ReportQueue."""

from django.conf import settings
from django.db import models
from django.utils import timezone


class ModerationAction(models.Model):
    """Audit log of all moderation actions taken."""

    class ActionType(models.TextChoices):
        BAN_USER = "ban_user", "Ban User"
        UNBAN_USER = "unban_user", "Unban User"
        WARN_USER = "warn_user", "Warn User"
        HIDE_POST = "hide_post", "Hide Post"
        UNHIDE_POST = "unhide_post", "Unhide Post"
        LOCK_THREAD = "lock_thread", "Lock Thread"
        UNLOCK_THREAD = "unlock_thread", "Unlock Thread"
        PIN_THREAD = "pin_thread", "Pin Thread"
        UNPIN_THREAD = "unpin_thread", "Unpin Thread"
        DELETE_THREAD = "delete_thread", "Delete Thread"
        EDIT_POST = "edit_post", "Edit Post"
        MOVE_THREAD = "move_thread", "Move Thread"
        RESOLVE_REPORT = "resolve_report", "Resolve Report"
        DISMISS_REPORT = "dismiss_report", "Dismiss Report"

    moderator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="moderation_actions",
    )
    action_type = models.CharField(max_length=20, choices=ActionType.choices)
    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="moderation_received",
    )
    target_thread = models.ForeignKey(
        "threads.Thread",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    target_post = models.ForeignKey(
        "posts.Post",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    reason = models.TextField()
    details = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional structured data about the action.",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "moderation_action"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.moderator.username}: {self.get_action_type_display()} at {self.created_at}"


class Ban(models.Model):
    """User bans with duration and reason tracking."""

    class BanType(models.TextChoices):
        TEMPORARY = "temporary", "Temporary"
        PERMANENT = "permanent", "Permanent"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bans",
    )
    banned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="bans_issued",
    )
    ban_type = models.CharField(max_length=10, choices=BanType.choices)
    reason = models.TextField()
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Null for permanent bans.",
    )
    is_active = models.BooleanField(default=True)
    unbanned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="unbans_issued",
    )
    unbanned_at = models.DateTimeField(null=True, blank=True)
    unban_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "moderation_ban"
        ordering = ["-created_at"]

    def __str__(self):
        status = "active" if self.is_active else "expired"
        return f"Ban on {self.user.username} ({status})"

    @property
    def is_expired(self):
        if not self.is_active:
            return True
        if self.ban_type == self.BanType.TEMPORARY and self.expires_at:
            return timezone.now() > self.expires_at
        return False


class Warning(models.Model):
    """Warnings issued to users by moderators."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="warnings",
    )
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="warnings_issued",
    )
    reason = models.TextField()
    related_post = models.ForeignKey(
        "posts.Post",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    related_thread = models.ForeignKey(
        "threads.Thread",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    is_acknowledged = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "moderation_warning"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Warning to {self.user.username} by {self.issued_by}"


class ReportQueue(models.Model):
    """Aggregated report queue for moderator review."""

    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    class QueueStatus(models.TextChoices):
        OPEN = "open", "Open"
        IN_REVIEW = "in_review", "In Review"
        RESOLVED = "resolved", "Resolved"
        DISMISSED = "dismissed", "Dismissed"

    reported_post = models.ForeignKey(
        "posts.Post",
        on_delete=models.CASCADE,
        related_name="queue_entries",
        null=True,
        blank=True,
    )
    reported_thread = models.ForeignKey(
        "threads.Thread",
        on_delete=models.CASCADE,
        related_name="queue_entries",
        null=True,
        blank=True,
    )
    reported_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reported_queue_entries",
    )
    report_count = models.PositiveIntegerField(default=1)
    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM,
    )
    status = models.CharField(
        max_length=10,
        choices=QueueStatus.choices,
        default=QueueStatus.OPEN,
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_reports",
    )
    resolution = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "moderation_reportqueue"
        ordering = ["-priority", "-report_count", "-created_at"]

    def __str__(self):
        target = self.reported_post or self.reported_thread
        return f"Report Queue #{self.pk} - {target}"
