"""Models for forums app: Forum, ForumCategory, ForumPermission."""

from django.conf import settings
from django.db import models
from django.utils.text import slugify


class ForumCategory(models.Model):
    """Top-level grouping for forums (e.g., 'General', 'Technical')."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(
        max_length=50,
        blank=True,
        help_text="CSS icon class (e.g., 'fas fa-code') or emoji",
    )
    order = models.PositiveIntegerField(default=0, db_index=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "forums_category"
        ordering = ["order", "name"]
        verbose_name_plural = "Forum Categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Forum(models.Model):
    """A discussion forum that belongs to a category."""

    category = models.ForeignKey(
        ForumCategory,
        on_delete=models.CASCADE,
        related_name="forums",
    )
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170, unique=True)
    description = models.TextField()
    icon = models.CharField(max_length=50, blank=True)
    order = models.PositiveIntegerField(default=0, db_index=True)
    is_active = models.BooleanField(default=True)
    is_locked = models.BooleanField(
        default=False,
        help_text="Locked forums do not accept new threads.",
    )
    moderators = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="moderated_forums",
        blank=True,
    )
    thread_count = models.PositiveIntegerField(default=0)
    post_count = models.PositiveIntegerField(default=0)
    last_post_at = models.DateTimeField(null=True, blank=True)
    last_post_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="last_posted_forums",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "forums_forum"
        ordering = ["category__order", "order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def update_counts(self):
        """Recalculate thread and post counts from the database."""
        self.thread_count = self.threads.filter(is_hidden=False).count()
        self.post_count = sum(
            t.reply_count for t in self.threads.filter(is_hidden=False)
        )
        last_thread = (
            self.threads.filter(is_hidden=False)
            .order_by("-last_reply_at")
            .first()
        )
        if last_thread:
            self.last_post_at = last_thread.last_reply_at
            self.last_post_by = last_thread.last_reply_by
        self.save(
            update_fields=[
                "thread_count",
                "post_count",
                "last_post_at",
                "last_post_by",
            ]
        )


class ForumPermission(models.Model):
    """Per-forum permission overrides for specific user groups."""

    class PermissionType(models.TextChoices):
        VIEW = "view", "Can View"
        CREATE_THREAD = "create_thread", "Can Create Thread"
        CREATE_POST = "create_post", "Can Create Post"
        MODERATE = "moderate", "Can Moderate"

    forum = models.ForeignKey(
        Forum,
        on_delete=models.CASCADE,
        related_name="permissions",
    )
    permission_type = models.CharField(
        max_length=20,
        choices=PermissionType.choices,
    )
    min_karma = models.IntegerField(
        default=0,
        help_text="Minimum karma required for this permission.",
    )
    allowed_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="forum_permissions",
        blank=True,
        help_text="Specific users allowed regardless of karma.",
    )
    is_restricted = models.BooleanField(
        default=False,
        help_text="If True, only explicitly allowed users can perform this action.",
    )

    class Meta:
        db_table = "forums_permission"
        unique_together = ["forum", "permission_type"]
        verbose_name_plural = "Forum Permissions"

    def __str__(self):
        return f"{self.forum.name} - {self.get_permission_type_display()}"

    def user_has_permission(self, user):
        """Check if a user satisfies this permission."""
        if user.is_staff or user.is_moderator:
            return True
        if self.is_restricted:
            return self.allowed_users.filter(pk=user.pk).exists()
        if self.allowed_users.filter(pk=user.pk).exists():
            return True
        profile = getattr(user, "profile", None)
        if profile and profile.karma >= self.min_karma:
            return True
        return False
