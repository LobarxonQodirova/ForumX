"""Serializers for posts app."""

from rest_framework import serializers

from .models import Post, PostEdit, PostReaction, PostReport


class PostEditSerializer(serializers.ModelSerializer):
    """Serializer for post edit history."""

    edited_by_username = serializers.CharField(
        source="edited_by.username", read_only=True, default=None
    )

    class Meta:
        model = PostEdit
        fields = [
            "id",
            "edited_by_username",
            "previous_content",
            "edit_reason",
            "created_at",
        ]


class PostSerializer(serializers.ModelSerializer):
    """Serializer for post details."""

    author_username = serializers.CharField(source="author.username", read_only=True)
    author_avatar = serializers.ImageField(source="author.avatar", read_only=True)
    author_karma = serializers.IntegerField(
        source="author.profile.karma", read_only=True
    )
    author_reputation_level = serializers.CharField(
        source="author.get_reputation_level", read_only=True
    )
    reply_count = serializers.SerializerMethodField()
    user_reaction = serializers.SerializerMethodField()
    depth = serializers.IntegerField(read_only=True)

    class Meta:
        model = Post
        fields = [
            "id",
            "thread",
            "parent",
            "author_username",
            "author_avatar",
            "author_karma",
            "author_reputation_level",
            "content",
            "content_html",
            "is_best_answer",
            "is_hidden",
            "upvote_count",
            "downvote_count",
            "score",
            "edit_count",
            "reply_count",
            "user_reaction",
            "depth",
            "created_at",
            "updated_at",
        ]

    def get_reply_count(self, obj):
        return obj.replies.filter(is_hidden=False).count()

    def get_user_reaction(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            reaction = PostReaction.objects.filter(
                post=obj, user=request.user
            ).first()
            return reaction.reaction_type if reaction else None
        return None


class PostCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a post."""

    class Meta:
        model = Post
        fields = ["thread", "parent", "content"]

    def validate_parent(self, value):
        if value and value.thread_id != self.initial_data.get("thread"):
            raise serializers.ValidationError(
                "Parent post must belong to the same thread."
            )
        return value

    def validate(self, attrs):
        thread = attrs["thread"]
        if thread.status != "open":
            raise serializers.ValidationError(
                {"thread": "Cannot post in a closed or archived thread."}
            )
        return attrs


class PostUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating a post."""

    edit_reason = serializers.CharField(max_length=255, required=False, default="")

    class Meta:
        model = Post
        fields = ["content", "edit_reason"]


class PostReactionSerializer(serializers.Serializer):
    """Serializer for reacting to a post."""

    reaction_type = serializers.ChoiceField(
        choices=PostReaction.ReactionType.choices,
    )


class PostReportSerializer(serializers.ModelSerializer):
    """Serializer for reporting a post."""

    reporter_username = serializers.CharField(
        source="reporter.username", read_only=True
    )

    class Meta:
        model = PostReport
        fields = [
            "id",
            "post",
            "reporter_username",
            "reason",
            "description",
            "status",
            "created_at",
        ]
        read_only_fields = ["status"]

    def validate(self, attrs):
        request = self.context.get("request")
        if request and PostReport.objects.filter(
            post=attrs["post"], reporter=request.user
        ).exists():
            raise serializers.ValidationError(
                "You have already reported this post."
            )
        return attrs
