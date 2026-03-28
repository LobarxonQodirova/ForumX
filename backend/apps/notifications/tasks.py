"""Celery tasks for notifications app."""

import logging

from celery import shared_task
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()
logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def send_reply_notifications(self, post_id):
    """Async task to send notifications when a new post is created."""
    from apps.posts.models import Post

    from .services import NotificationService

    try:
        post = Post.objects.select_related(
            "author", "thread", "thread__author", "parent", "parent__author"
        ).get(pk=post_id)

        NotificationService.notify_thread_reply(post)
        NotificationService.notify_mentions(post)

    except Post.DoesNotExist:
        logger.warning(f"Post {post_id} not found for notification")
    except Exception as exc:
        logger.error(f"Error sending reply notifications for post {post_id}: {exc}")
        self.retry(exc=exc, countdown=60)


@shared_task(bind=True, max_retries=3)
def send_vote_notification(self, post_id, voter_id):
    """Async task to send notification when a post receives an upvote."""
    from apps.posts.models import Post

    from .services import NotificationService

    try:
        post = Post.objects.select_related("author", "thread").get(pk=post_id)
        voter = User.objects.get(pk=voter_id)
        NotificationService.notify_upvote(post, voter)
    except (Post.DoesNotExist, User.DoesNotExist):
        logger.warning(f"Post {post_id} or voter {voter_id} not found")
    except Exception as exc:
        logger.error(f"Error sending vote notification: {exc}")
        self.retry(exc=exc, countdown=60)


@shared_task
def send_badge_notification(user_id, badge_id):
    """Async task to send notification when a user earns a badge."""
    from apps.accounts.models import Badge

    from .services import NotificationService

    try:
        user = User.objects.get(pk=user_id)
        badge = Badge.objects.get(pk=badge_id)
        NotificationService.notify_badge_earned(user, badge)
    except (User.DoesNotExist, Badge.DoesNotExist) as e:
        logger.warning(f"Badge notification error: {e}")


@shared_task
def cleanup_old_notifications():
    """Remove read notifications older than 90 days."""
    from .models import Notification

    cutoff = timezone.now() - timezone.timedelta(days=90)
    count, _ = Notification.objects.filter(
        is_read=True, created_at__lt=cutoff
    ).delete()
    logger.info(f"Cleaned up {count} old notifications")


@shared_task
def send_digest_emails():
    """Send daily digest emails to users with unread notifications."""
    from django.core.mail import send_mail

    from .models import Notification

    # Get users with unread notifications from the last 24 hours
    cutoff = timezone.now() - timezone.timedelta(hours=24)
    users_with_notifs = (
        User.objects.filter(
            notifications__is_read=False,
            notifications__created_at__gte=cutoff,
            is_active=True,
        )
        .distinct()
    )

    for user in users_with_notifs:
        profile = getattr(user, "profile", None)
        if not profile or not profile.email_on_reply:
            continue

        unread = Notification.objects.filter(
            recipient=user,
            is_read=False,
            created_at__gte=cutoff,
        ).order_by("-created_at")[:10]

        if not unread:
            continue

        notification_lines = []
        for n in unread:
            notification_lines.append(f"- {n.title}: {n.message}")

        body = (
            f"Hello {user.username},\n\n"
            f"You have {unread.count()} new notifications on ForumX:\n\n"
            + "\n".join(notification_lines)
            + "\n\nVisit ForumX to see all your notifications.\n\n-- ForumX Team"
        )

        try:
            send_mail(
                subject=f"ForumX Daily Digest - {unread.count()} new notifications",
                message=body,
                from_email="noreply@forumx.com",
                recipient_list=[user.email],
                fail_silently=True,
            )
        except Exception as e:
            logger.error(f"Failed to send digest to {user.username}: {e}")
