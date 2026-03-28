"""Serializers for reputation app."""

from rest_framework import serializers

from apps.accounts.models import Badge, Reputation, UserBadge

from .models import Achievement, UserAchievement


class ReputationHistorySerializer(serializers.ModelSerializer):
    """Serializer for reputation history entries."""

    class Meta:
        model = Reputation
        fields = [
            "id",
            "reputation_type",
            "amount",
            "description",
            "source_thread",
            "source_post",
            "created_at",
        ]


class BadgeDetailSerializer(serializers.ModelSerializer):
    """Serializer for badge details."""

    awarded_count = serializers.IntegerField(
        source="awarded_to.count", read_only=True
    )

    class Meta:
        model = Badge
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "icon",
            "tier",
            "karma_bonus",
            "is_automatic",
            "criteria",
            "awarded_count",
            "created_at",
        ]


class UserBadgeDetailSerializer(serializers.ModelSerializer):
    """Serializer for user badge details."""

    badge = BadgeDetailSerializer(read_only=True)

    class Meta:
        model = UserBadge
        fields = ["id", "badge", "reason", "awarded_at"]


class AchievementSerializer(serializers.ModelSerializer):
    """Serializer for achievements."""

    class Meta:
        model = Achievement
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "icon",
            "category",
            "threshold",
            "karma_reward",
            "is_active",
        ]


class UserAchievementSerializer(serializers.ModelSerializer):
    """Serializer for user achievements."""

    achievement = AchievementSerializer(read_only=True)

    class Meta:
        model = UserAchievement
        fields = ["id", "achievement", "unlocked_at"]


class ReputationSummarySerializer(serializers.Serializer):
    """Summarized reputation data for a user."""

    username = serializers.CharField()
    karma = serializers.IntegerField()
    reputation_level = serializers.CharField()
    total_upvotes = serializers.IntegerField()
    total_downvotes = serializers.IntegerField()
    badge_count = serializers.IntegerField()
    achievement_count = serializers.IntegerField()
    recent_history = ReputationHistorySerializer(many=True)
