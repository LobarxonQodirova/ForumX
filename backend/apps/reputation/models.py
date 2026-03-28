"""
Models for reputation app.

Note: The core Reputation, Badge, and UserBadge models live in apps.accounts.models
since they are tightly coupled with the User model. This app provides the Achievement
model and the API endpoints for reputation/badge management.
"""

from django.conf import settings
from django.db import models


class Achievement(models.Model):
    """
    Milestone achievements that users can unlock.
    Unlike badges (which are manually or criteria-based),
    achievements are tied to specific numeric milestones.
    """

    class AchievementCategory(models.TextChoices):
        POSTING = "posting", "Posting"
        VOTING = "voting", "Voting"
        REPUTATION = "reputation", "Reputation"
        SOCIAL = "social", "Social"
        MODERATION = "moderation", "Moderation"

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField()
    icon = models.CharField(max_length=50, blank=True)
    category = models.CharField(
        max_length=20,
        choices=AchievementCategory.choices,
    )
    threshold = models.PositiveIntegerField(
        help_text="Numeric threshold to unlock (e.g., 100 posts).",
    )
    field_to_check = models.CharField(
        max_length=100,
        help_text="Dot-notation path to the field to check (e.g., 'profile.posts_count').",
    )
    karma_reward = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "reputation_achievement"
        ordering = ["category", "threshold"]

    def __str__(self):
        return f"{self.name} ({self.category}: {self.threshold})"

    def check_user(self, user):
        """Check if a user qualifies for this achievement."""
        try:
            obj = user
            for attr in self.field_to_check.split("."):
                obj = getattr(obj, attr)
            if callable(obj):
                obj = obj()
            return obj >= self.threshold
        except (AttributeError, TypeError):
            return False


class UserAchievement(models.Model):
    """Tracks achievements unlocked by users."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="achievements",
    )
    achievement = models.ForeignKey(
        Achievement,
        on_delete=models.CASCADE,
        related_name="unlocked_by",
    )
    unlocked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "reputation_userachievement"
        unique_together = ["user", "achievement"]
        ordering = ["-unlocked_at"]

    def __str__(self):
        return f"{self.user.username} unlocked '{self.achievement.name}'"
