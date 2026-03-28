"""Notification services for creating and managing notifications."""

import logging
import re

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.template.loader import render_to_string

from .models import Notification

User = get_user_model()
logger = logging.getLogger(__name__)


class NotificationService:
    """Service class for creating and delivering notifications."""

    @staticmethod
    def create_notification(
        recipient,
        notification_type,
        title,
        message="",
        sender=None,
        link="",
        related_thread=None,
        related_post=None,
    ):
        """Create a notification and optionally send an email."""
        # Don't notify yourself
        if sender and sender == recipient:
            return None

        notification = Notification.objects.create(
            recipient=recipient,
            sender=sender,
            notification_type=notification_type,
            title=title,
            message=message,
            link=link,
            related_thread=related_thread,
            related_post=related_post,
        )

        # Check if user wants email notifications for this type
        profile = getattr(recipient, "profile", None)
        if profile:
            should_email = False
            if notification_type == Notification.NotificationType.REPLY and profile.email_on_reply:
                should_email = True
            elif notification_type == Notification.NotificationType.MENTION and profile.email_on_mention:
                should_email = True
            elif notification_type == Notification.NotificationType.THREAD_SUBSCRIPTION and profile.email_on_thread_reply:
                should_email = True

            if should_email:
                NotificationService._send_email_notification(notification)

        return notification

    @staticmethod
    def _send_email_notification(notification):
        """Send an email for a notification."""
        try:
            subject = f"ForumX: {notification.title}"
            message = (
                f"Hello {notification.recipient.username},\n\n"
                f"{notification.message}\n\n"
                f"View it on ForumX: {notification.link}\n\n"
                f"-- ForumX Team"
            )
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.EMAIL_HOST_USER or "noreply@forumx.com",
                recipient_list=[notification.recipient.email],
                fail_silently=True,
            )
            notification.is_emailed = True
            notification.save(update_fields=["is_emailed"])
        except Exception as e:
            logger.error(f"Failed to send email notification: {e}")

    @staticmethod
    def notify_thread_reply(post):
        """Notify thread author and subscribers about a new reply."""
        thread = post.thread
        author = post.author

        # Notify thread author
        if thread.author != author:
            NotificationService.create_notification(
                recipient=thread.author,
                notification_type=Notification.NotificationType.REPLY,
                title=f"{author.username} replied to your thread",
                message=f'New reply in "{thread.title[:60]}"',
                sender=author,
                link=f"/threads/{thread.slug}#post-{post.pk}",
                related_thread=thread,
                related_post=post,
            )

        # Notify parent post author (for nested replies)
        if post.parent and post.parent.author != author:
            NotificationService.create_notification(
                recipient=post.parent.author,
                notification_type=Notification.NotificationType.REPLY,
                title=f"{author.username} replied to your post",
                message=f'In thread "{thread.title[:60]}"',
                sender=author,
                link=f"/threads/{thread.slug}#post-{post.pk}",
                related_thread=thread,
                related_post=post,
            )

        # Notify thread subscribers
        from apps.threads.models import ThreadSubscription

        subscribers = ThreadSubscription.objects.filter(thread=thread).exclude(
            user__in=[author, thread.author]
        )
        for sub in subscribers:
            NotificationService.create_notification(
                recipient=sub.user,
                notification_type=Notification.NotificationType.THREAD_SUBSCRIPTION,
                title=f"New reply in subscribed thread",
                message=f'{author.username} replied in "{thread.title[:60]}"',
                sender=author,
                link=f"/threads/{thread.slug}#post-{post.pk}",
                related_thread=thread,
                related_post=post,
            )

    @staticmethod
    def notify_mentions(post):
        """Parse @mentions in post content and notify mentioned users."""
        pattern = r"@(\w+)"
        mentions = set(re.findall(pattern, post.content))

        for username in mentions:
            try:
                user = User.objects.get(username=username)
                if user != post.author:
                    NotificationService.create_notification(
                        recipient=user,
                        notification_type=Notification.NotificationType.MENTION,
                        title=f"{post.author.username} mentioned you",
                        message=f'In thread "{post.thread.title[:60]}"',
                        sender=post.author,
                        link=f"/threads/{post.thread.slug}#post-{post.pk}",
                        related_thread=post.thread,
                        related_post=post,
                    )
            except User.DoesNotExist:
                pass

    @staticmethod
    def notify_upvote(post, voter):
        """Notify post author about receiving an upvote."""
        if post.author != voter:
            NotificationService.create_notification(
                recipient=post.author,
                notification_type=Notification.NotificationType.UPVOTE,
                title=f"{voter.username} upvoted your post",
                message=f'In thread "{post.thread.title[:60]}"',
                sender=voter,
                link=f"/threads/{post.thread.slug}#post-{post.pk}",
                related_thread=post.thread,
                related_post=post,
            )

    @staticmethod
    def notify_badge_earned(user, badge):
        """Notify a user about earning a badge."""
        NotificationService.create_notification(
            recipient=user,
            notification_type=Notification.NotificationType.BADGE,
            title=f'You earned the "{badge.name}" badge!',
            message=badge.description,
            link="/profile/badges",
        )

    @staticmethod
    def get_unread_count(user):
        """Get the count of unread notifications for a user."""
        return Notification.objects.filter(recipient=user, is_read=False).count()

    @staticmethod
    def mark_all_read(user):
        """Mark all notifications as read for a user."""
        Notification.objects.filter(recipient=user, is_read=False).update(is_read=True)
