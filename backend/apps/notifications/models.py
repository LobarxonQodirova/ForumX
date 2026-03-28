"""Models for notifications app."""

from django.conf import settings
from django.db import models


class Notification(models.Model):
    """User notification model."""

    class NotificationType(models.TextChoices):
        REPLY = "reply", "Reply to Thread"
        MENTION = "mention", "Mentioned in Post"
        UPVOTE = "upvote", "Upvote Received"
        BEST_ANSWER = "best_answer", "Best Answer Selected"
        BADGE = "badge", "Badge Earned"
        WARNING = "warning", "Warning Received"
        BAN = "ban", "Account Banned"
        THREAD_SUBSCRIPTION = "thread_sub", "Subscribed Thread Activity"
        SYSTEM = "system", "System Notification"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sent_notifications",
    )
    notification_type = models.CharField(
        max_length=15,
        choices=NotificationType.choices,
    )
    title = models.CharField(max_length=200)
    message = models.TextField(blank=True)
    link = models.CharField(
        max_length=500,
        blank=True,
        help_text="URL or route path for the notification target.",
    )
    related_thread = models.ForeignKey(
        "threads.Thread",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    related_post = models.ForeignKey(
        "posts.Post",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    is_read = models.BooleanField(default=False, db_index=True)
    is_emailed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "notifications_notification"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "is_read", "-created_at"]),
        ]

    def __str__(self):
        return f"[{self.notification_type}] {self.title} -> {self.recipient.username}"
