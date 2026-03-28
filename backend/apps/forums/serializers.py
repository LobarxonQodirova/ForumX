"""Serializers for forums app."""

from rest_framework import serializers

from .models import Forum, ForumCategory, ForumPermission


class ForumPermissionSerializer(serializers.ModelSerializer):
    """Serializer for forum-level permissions."""

    class Meta:
        model = ForumPermission
        fields = [
            "id",
            "permission_type",
            "min_karma",
            "is_restricted",
        ]


class ForumSerializer(serializers.ModelSerializer):
    """Serializer for forum details."""

    category_name = serializers.CharField(source="category.name", read_only=True)
    moderator_usernames = serializers.SerializerMethodField()
    last_post_by_username = serializers.CharField(
        source="last_post_by.username", read_only=True, default=None
    )

    class Meta:
        model = Forum
        fields = [
            "id",
            "category",
            "category_name",
            "name",
            "slug",
            "description",
            "icon",
            "order",
            "is_active",
            "is_locked",
            "moderator_usernames",
            "thread_count",
            "post_count",
            "last_post_at",
            "last_post_by_username",
            "created_at",
        ]
        read_only_fields = [
            "slug",
            "thread_count",
            "post_count",
            "last_post_at",
            "last_post_by_username",
        ]

    def get_moderator_usernames(self, obj):
        return list(obj.moderators.values_list("username", flat=True))


class ForumCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a forum."""

    class Meta:
        model = Forum
        fields = [
            "category",
            "name",
            "description",
            "icon",
            "order",
        ]


class ForumCategorySerializer(serializers.ModelSerializer):
    """Serializer for forum categories with nested forums."""

    forums = ForumSerializer(many=True, read_only=True)

    class Meta:
        model = ForumCategory
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "icon",
            "order",
            "is_active",
            "forums",
        ]
        read_only_fields = ["slug"]


class ForumCategoryListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for category listings."""

    forum_count = serializers.IntegerField(source="forums.count", read_only=True)

    class Meta:
        model = ForumCategory
        fields = ["id", "name", "slug", "description", "icon", "order", "forum_count"]
