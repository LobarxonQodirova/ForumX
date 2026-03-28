"""User accounts, profiles, reputation, and badges models."""

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """Custom user model with extended fields for the forum."""

    email = models.EmailField(unique=True)
    bio = models.TextField(max_length=500, blank=True)
    avatar = models.ImageField(upload_to="avatars/%Y/%m/", blank=True, null=True)
    website = models.URLField(blank=True)
    location = models.CharField(max_length=100, blank=True)
    is_moderator = models.BooleanField(default=False)
    is_banned = models.BooleanField(default=False)
    ban_reason = models.TextField(blank=True)
    ban_expires = models.DateTimeField(null=True, blank=True)
    email_verified = models.BooleanField(default=False)
    last_seen = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        db_table = "accounts_user"
        ordering = ["-date_joined"]

    def __str__(self):
        return self.username

    @property
    def is_active_ban(self):
        if not self.is_banned:
            return False
        if self.ban_expires and self.ban_expires < timezone.now():
            return False
        return True

    def get_reputation_level(self):
        karma = getattr(self, "_karma", None)
        if karma is None:
            karma = self.profile.karma if hasattr(self, "profile") else 0
        levels = settings.FORUMX["REPUTATION_LEVELS"]
        current_level = "Newcomer"
        for threshold, level_name in sorted(levels.items()):
            if karma >= threshold:
                current_level = level_name
        return current_level


class UserProfile(models.Model):
    """Extended user profile with karma and stats."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    karma = models.IntegerField(default=0, db_index=True)
    reputation_level = models.CharField(max_length=50, default="Newcomer")
    threads_count = models.PositiveIntegerField(default=0)
    posts_count = models.PositiveIntegerField(default=0)
    upvotes_received = models.PositiveIntegerField(default=0)
    downvotes_received = models.PositiveIntegerField(default=0)
    best_answers_count = models.PositiveIntegerField(default=0)
    github_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    signature = models.CharField(max_length=255, blank=True)
    show_email = models.BooleanField(default=False)
    email_on_reply = models.BooleanField(default=True)
    email_on_mention = models.BooleanField(default=True)
    email_on_thread_reply = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "accounts_userprofile"

    def __str__(self):
        return f"{self.user.username}'s profile"

    def update_karma(self, amount):
        self.karma = models.F("karma") + amount
        self.save(update_fields=["karma"])
        self.refresh_from_db()
        self.reputation_level = self.user.get_reputation_level()
        self.save(update_fields=["reputation_level"])


class Reputation(models.Model):
    """Tracks reputation history for a user."""

    class ReputationType(models.TextChoices):
        UPVOTE_RECEIVED = "upvote_received", "Upvote Received"
        DOWNVOTE_RECEIVED = "downvote_received", "Downvote Received"
        POST_CREATED = "post_created", "Post Created"
        THREAD_CREATED = "thread_created", "Thread Created"
        BEST_ANSWER = "best_answer", "Best Answer"
        BADGE_AWARDED = "badge_awarded", "Badge Awarded"
        MANUAL_ADJUSTMENT = "manual_adjustment", "Manual Adjustment"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reputation_history",
    )
    reputation_type = models.CharField(
        max_length=30,
        choices=ReputationType.choices,
    )
    amount = models.IntegerField()
    description = models.CharField(max_length=255)
    source_thread = models.ForeignKey(
        "threads.Thread",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    source_post = models.ForeignKey(
        "posts.Post",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "accounts_reputation"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username}: {self.amount:+d} ({self.reputation_type})"


class Badge(models.Model):
    """Badge definitions that users can earn."""

    class BadgeTier(models.TextChoices):
        BRONZE = "bronze", "Bronze"
        SILVER = "silver", "Silver"
        GOLD = "gold", "Gold"
        PLATINUM = "platinum", "Platinum"

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField()
    icon = models.CharField(max_length=50, help_text="CSS icon class or emoji")
    tier = models.CharField(max_length=20, choices=BadgeTier.choices)
    criteria = models.JSONField(
        default=dict,
        help_text="JSON criteria for automatic badge awarding",
    )
    is_automatic = models.BooleanField(
        default=True,
        help_text="Whether this badge is awarded automatically",
    )
    karma_bonus = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "accounts_badge"
        ordering = ["tier", "name"]

    def __str__(self):
        return f"{self.name} ({self.tier})"


class UserBadge(models.Model):
    """Tracks badges earned by users."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="earned_badges",
    )
    badge = models.ForeignKey(
        Badge,
        on_delete=models.CASCADE,
        related_name="awarded_to",
    )
    awarded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="badges_awarded",
    )
    reason = models.CharField(max_length=255, blank=True)
    awarded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "accounts_userbadge"
        unique_together = ["user", "badge"]
        ordering = ["-awarded_at"]

    def __str__(self):
        return f"{self.user.username} - {self.badge.name}"
