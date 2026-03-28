"""Serializers for moderation app."""

from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Ban, ModerationAction, ReportQueue, Warning

User = get_user_model()


class ModerationActionSerializer(serializers.ModelSerializer):
    """Serializer for moderation action logs."""

    moderator_username = serializers.CharField(
        source="moderator.username", read_only=True
    )
    target_username = serializers.CharField(
        source="target_user.username", read_only=True, default=None
    )

    class Meta:
        model = ModerationAction
        fields = [
            "id",
            "moderator_username",
            "action_type",
            "target_username",
            "target_thread",
            "target_post",
            "reason",
            "details",
            "created_at",
        ]
        read_only_fields = ["moderator_username", "created_at"]


class BanSerializer(serializers.ModelSerializer):
    """Serializer for user bans."""

    user_username = serializers.CharField(source="user.username", read_only=True)
    banned_by_username = serializers.CharField(
        source="banned_by.username", read_only=True
    )
    is_expired = serializers.BooleanField(read_only=True)

    class Meta:
        model = Ban
        fields = [
            "id",
            "user",
            "user_username",
            "banned_by_username",
            "ban_type",
            "reason",
            "expires_at",
            "is_active",
            "is_expired",
            "created_at",
        ]
        read_only_fields = ["is_active", "created_at"]


class BanCreateSerializer(serializers.Serializer):
    """Serializer for creating a ban."""

    username = serializers.CharField()
    ban_type = serializers.ChoiceField(choices=Ban.BanType.choices)
    reason = serializers.CharField()
    duration_hours = serializers.IntegerField(
        required=False,
        min_value=1,
        help_text="Duration in hours for temporary bans.",
    )

    def validate_username(self, value):
        try:
            user = User.objects.get(username=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found.")
        if user.is_staff:
            raise serializers.ValidationError("Cannot ban staff members.")
        return value

    def validate(self, attrs):
        if attrs["ban_type"] == Ban.BanType.TEMPORARY and not attrs.get("duration_hours"):
            raise serializers.ValidationError(
                {"duration_hours": "Duration is required for temporary bans."}
            )
        return attrs


class WarningSerializer(serializers.ModelSerializer):
    """Serializer for user warnings."""

    user_username = serializers.CharField(source="user.username", read_only=True)
    issued_by_username = serializers.CharField(
        source="issued_by.username", read_only=True
    )

    class Meta:
        model = Warning
        fields = [
            "id",
            "user_username",
            "issued_by_username",
            "reason",
            "related_post",
            "related_thread",
            "is_acknowledged",
            "acknowledged_at",
            "created_at",
        ]
        read_only_fields = ["is_acknowledged", "acknowledged_at", "created_at"]


class WarningCreateSerializer(serializers.Serializer):
    """Serializer for creating a warning."""

    username = serializers.CharField()
    reason = serializers.CharField()
    related_post = serializers.IntegerField(required=False)
    related_thread = serializers.IntegerField(required=False)


class ReportQueueSerializer(serializers.ModelSerializer):
    """Serializer for the report queue."""

    reported_username = serializers.CharField(
        source="reported_user.username", read_only=True
    )
    assigned_to_username = serializers.CharField(
        source="assigned_to.username", read_only=True, default=None
    )

    class Meta:
        model = ReportQueue
        fields = [
            "id",
            "reported_post",
            "reported_thread",
            "reported_username",
            "report_count",
            "priority",
            "status",
            "assigned_to_username",
            "resolution",
            "created_at",
            "updated_at",
        ]


class ReportQueueActionSerializer(serializers.Serializer):
    """Serializer for taking action on a report queue item."""

    action = serializers.ChoiceField(choices=["resolve", "dismiss", "assign", "escalate"])
    resolution = serializers.CharField(required=False, default="")
    assign_to = serializers.CharField(required=False)
