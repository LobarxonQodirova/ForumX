"""Business logic services for the moderation app."""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from .models import Ban, ModerationAction, ReportQueue, Warning

User = get_user_model()


class ModerationService:
    """Centralized moderation business logic."""

    def ban_user(self, moderator, username, ban_type, reason, duration_hours=None):
        """Ban a user and update their account status."""
        user = User.objects.get(username=username)

        expires_at = None
        if ban_type == Ban.BanType.TEMPORARY and duration_hours:
            expires_at = timezone.now() + timedelta(hours=duration_hours)

        ban = Ban.objects.create(
            user=user,
            banned_by=moderator,
            ban_type=ban_type,
            reason=reason,
            expires_at=expires_at,
        )

        # Update user account status
        user.is_banned = True
        user.ban_reason = reason
        user.ban_expires = expires_at
        user.save(update_fields=["is_banned", "ban_reason", "ban_expires"])

        # Log the moderation action
        ModerationAction.objects.create(
            moderator=moderator,
            action_type=ModerationAction.ActionType.BAN_USER,
            target_user=user,
            reason=reason,
            details={
                "ban_type": ban_type,
                "duration_hours": duration_hours,
                "expires_at": expires_at.isoformat() if expires_at else None,
            },
        )

        return ban

    def unban_user(self, moderator, ban, reason=""):
        """Lift a ban on a user."""
        ban.is_active = False
        ban.unbanned_by = moderator
        ban.unbanned_at = timezone.now()
        ban.unban_reason = reason
        ban.save(update_fields=["is_active", "unbanned_by", "unbanned_at", "unban_reason"])

        user = ban.user
        # Check if user has any other active bans
        active_bans = Ban.objects.filter(user=user, is_active=True).exclude(pk=ban.pk)
        if not active_bans.exists():
            user.is_banned = False
            user.ban_reason = ""
            user.ban_expires = None
            user.save(update_fields=["is_banned", "ban_reason", "ban_expires"])

        ModerationAction.objects.create(
            moderator=moderator,
            action_type=ModerationAction.ActionType.UNBAN_USER,
            target_user=user,
            reason=reason,
        )

    def warn_user(self, moderator, username, reason, related_post_id=None, related_thread_id=None):
        """Issue a warning to a user."""
        user = User.objects.get(username=username)

        warning = Warning.objects.create(
            user=user,
            issued_by=moderator,
            reason=reason,
            related_post_id=related_post_id,
            related_thread_id=related_thread_id,
        )

        ModerationAction.objects.create(
            moderator=moderator,
            action_type=ModerationAction.ActionType.WARN_USER,
            target_user=user,
            reason=reason,
            target_post_id=related_post_id,
            target_thread_id=related_thread_id,
        )

        # Auto-ban after 3 warnings within 30 days
        recent_warnings = Warning.objects.filter(
            user=user,
            created_at__gte=timezone.now() - timedelta(days=30),
        ).count()

        if recent_warnings >= 3:
            active_ban = Ban.objects.filter(user=user, is_active=True).exists()
            if not active_ban:
                self.ban_user(
                    moderator=moderator,
                    username=username,
                    ban_type=Ban.BanType.TEMPORARY,
                    reason=f"Auto-ban: {recent_warnings} warnings in 30 days",
                    duration_hours=72,
                )

        return warning

    def handle_report(self, moderator, report, action, resolution="", assign_to_username=None):
        """Process a report queue item."""
        if action == "resolve":
            report.status = ReportQueue.QueueStatus.RESOLVED
            report.resolution = resolution
            report.assigned_to = moderator
            report.save(update_fields=["status", "resolution", "assigned_to", "updated_at"])

            ModerationAction.objects.create(
                moderator=moderator,
                action_type=ModerationAction.ActionType.RESOLVE_REPORT,
                target_user=report.reported_user,
                target_post=report.reported_post,
                target_thread=report.reported_thread,
                reason=resolution or "Report resolved",
            )

        elif action == "dismiss":
            report.status = ReportQueue.QueueStatus.DISMISSED
            report.resolution = resolution or "Dismissed"
            report.assigned_to = moderator
            report.save(update_fields=["status", "resolution", "assigned_to", "updated_at"])

            ModerationAction.objects.create(
                moderator=moderator,
                action_type=ModerationAction.ActionType.DISMISS_REPORT,
                target_user=report.reported_user,
                target_post=report.reported_post,
                target_thread=report.reported_thread,
                reason=resolution or "Report dismissed",
            )

        elif action == "assign":
            if assign_to_username:
                try:
                    assign_to = User.objects.get(username=assign_to_username)
                    report.assigned_to = assign_to
                    report.status = ReportQueue.QueueStatus.IN_REVIEW
                    report.save(update_fields=["assigned_to", "status", "updated_at"])
                except User.DoesNotExist:
                    pass

        elif action == "escalate":
            report.priority = ReportQueue.Priority.CRITICAL
            report.save(update_fields=["priority", "updated_at"])

    def hide_post(self, moderator, post, reason=""):
        """Hide a post and log the action."""
        post.is_hidden = True
        post.save(update_fields=["is_hidden"])

        ModerationAction.objects.create(
            moderator=moderator,
            action_type=ModerationAction.ActionType.HIDE_POST,
            target_user=post.author,
            target_post=post,
            target_thread=post.thread,
            reason=reason,
        )

    def lock_thread(self, moderator, thread, reason=""):
        """Lock a thread and log the action."""
        from apps.threads.models import Thread

        thread.status = Thread.ThreadStatus.CLOSED
        thread.save(update_fields=["status"])

        ModerationAction.objects.create(
            moderator=moderator,
            action_type=ModerationAction.ActionType.LOCK_THREAD,
            target_user=thread.author,
            target_thread=thread,
            reason=reason,
        )

    def move_thread(self, moderator, thread, new_forum, reason=""):
        """Move a thread to a different forum."""
        old_forum = thread.forum
        thread.forum = new_forum
        thread.save(update_fields=["forum"])

        ModerationAction.objects.create(
            moderator=moderator,
            action_type=ModerationAction.ActionType.MOVE_THREAD,
            target_user=thread.author,
            target_thread=thread,
            reason=reason,
            details={
                "from_forum": old_forum.slug,
                "to_forum": new_forum.slug,
            },
        )

        # Update forum counts
        old_forum.update_counts()
        new_forum.update_counts()
