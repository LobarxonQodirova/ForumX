"""Serializers for accounts app."""

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Badge, Reputation, UserBadge, UserProfile

User = get_user_model()


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile details."""

    class Meta:
        model = UserProfile
        fields = [
            "karma",
            "reputation_level",
            "threads_count",
            "posts_count",
            "upvotes_received",
            "downvotes_received",
            "best_answers_count",
            "github_url",
            "twitter_url",
            "signature",
            "show_email",
            "email_on_reply",
            "email_on_mention",
            "email_on_thread_reply",
        ]
        read_only_fields = [
            "karma",
            "reputation_level",
            "threads_count",
            "posts_count",
            "upvotes_received",
            "downvotes_received",
            "best_answers_count",
        ]


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user data."""

    profile = UserProfileSerializer(read_only=True)
    reputation_level = serializers.CharField(source="get_reputation_level", read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "bio",
            "avatar",
            "website",
            "location",
            "is_moderator",
            "date_joined",
            "last_seen",
            "profile",
            "reputation_level",
        ]
        read_only_fields = ["id", "is_moderator", "date_joined", "last_seen"]


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""

    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["username", "email", "password", "password_confirm"]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password_confirm": "Passwords do not match."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        user = User.objects.create_user(**validated_data)
        UserProfile.objects.create(user=user)
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile."""

    profile = UserProfileSerializer()

    class Meta:
        model = User
        fields = ["username", "bio", "avatar", "website", "location", "profile"]

    def update(self, instance, validated_data):
        profile_data = validated_data.pop("profile", {})
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if profile_data:
            profile = instance.profile
            for attr, value in profile_data.items():
                setattr(profile, attr, value)
            profile.save()

        return instance


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password changes."""

    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value


class BadgeSerializer(serializers.ModelSerializer):
    """Serializer for badge definitions."""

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
        ]


class UserBadgeSerializer(serializers.ModelSerializer):
    """Serializer for earned badges."""

    badge = BadgeSerializer(read_only=True)
    awarded_by_username = serializers.CharField(
        source="awarded_by.username", read_only=True, default=None
    )

    class Meta:
        model = UserBadge
        fields = ["id", "badge", "awarded_by_username", "reason", "awarded_at"]


class ReputationSerializer(serializers.ModelSerializer):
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
