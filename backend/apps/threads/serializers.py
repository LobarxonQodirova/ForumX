"""Serializers for threads app."""

from rest_framework import serializers

from .models import (
    PollOption,
    PollVote,
    Thread,
    ThreadPoll,
    ThreadSubscription,
    ThreadTag,
)


class ThreadTagSerializer(serializers.ModelSerializer):
    """Serializer for thread tags."""

    class Meta:
        model = ThreadTag
        fields = ["id", "name", "slug", "description", "color", "usage_count"]
        read_only_fields = ["slug", "usage_count"]


class PollOptionSerializer(serializers.ModelSerializer):
    """Serializer for poll options."""

    percentage = serializers.FloatField(read_only=True)

    class Meta:
        model = PollOption
        fields = ["id", "text", "vote_count", "order", "percentage"]
        read_only_fields = ["vote_count"]


class ThreadPollSerializer(serializers.ModelSerializer):
    """Serializer for thread polls with nested options."""

    options = PollOptionSerializer(many=True, read_only=True)
    is_open = serializers.BooleanField(read_only=True)

    class Meta:
        model = ThreadPoll
        fields = [
            "id",
            "question",
            "allow_multiple",
            "closes_at",
            "total_votes",
            "is_open",
            "options",
            "created_at",
        ]
        read_only_fields = ["total_votes"]


class PollCreateSerializer(serializers.Serializer):
    """Serializer for creating a poll with options inline."""

    question = serializers.CharField(max_length=300)
    allow_multiple = serializers.BooleanField(default=False)
    closes_at = serializers.DateTimeField(required=False, allow_null=True)
    options = serializers.ListField(
        child=serializers.CharField(max_length=200),
        min_length=2,
        max_length=10,
    )


class ThreadListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for thread listings."""

    author_username = serializers.CharField(source="author.username", read_only=True)
    author_avatar = serializers.ImageField(source="author.avatar", read_only=True)
    forum_name = serializers.CharField(source="forum.name", read_only=True)
    forum_slug = serializers.CharField(source="forum.slug", read_only=True)
    tags = ThreadTagSerializer(many=True, read_only=True)
    has_poll = serializers.SerializerMethodField()

    class Meta:
        model = Thread
        fields = [
            "id",
            "title",
            "slug",
            "author_username",
            "author_avatar",
            "forum_name",
            "forum_slug",
            "status",
            "is_pinned",
            "is_featured",
            "tags",
            "view_count",
            "reply_count",
            "score",
            "has_poll",
            "last_reply_at",
            "created_at",
        ]

    def get_has_poll(self, obj):
        return hasattr(obj, "poll")


class ThreadDetailSerializer(serializers.ModelSerializer):
    """Full serializer for thread detail view."""

    author_username = serializers.CharField(source="author.username", read_only=True)
    author_avatar = serializers.ImageField(source="author.avatar", read_only=True)
    author_karma = serializers.IntegerField(source="author.profile.karma", read_only=True)
    forum_name = serializers.CharField(source="forum.name", read_only=True)
    forum_slug = serializers.CharField(source="forum.slug", read_only=True)
    tags = ThreadTagSerializer(many=True, read_only=True)
    poll = ThreadPollSerializer(read_only=True)
    is_subscribed = serializers.SerializerMethodField()

    class Meta:
        model = Thread
        fields = [
            "id",
            "forum",
            "forum_name",
            "forum_slug",
            "author_username",
            "author_avatar",
            "author_karma",
            "title",
            "slug",
            "content",
            "content_html",
            "status",
            "is_pinned",
            "is_featured",
            "tags",
            "poll",
            "view_count",
            "reply_count",
            "upvote_count",
            "downvote_count",
            "score",
            "is_subscribed",
            "last_reply_at",
            "created_at",
            "updated_at",
        ]

    def get_is_subscribed(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return ThreadSubscription.objects.filter(
                user=request.user, thread=obj
            ).exists()
        return False


class ThreadCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new thread."""

    tag_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=ThreadTag.objects.all(),
        required=False,
    )
    poll = PollCreateSerializer(required=False)

    class Meta:
        model = Thread
        fields = ["forum", "title", "content", "tag_ids", "poll"]

    def create(self, validated_data):
        tag_ids = validated_data.pop("tag_ids", [])
        poll_data = validated_data.pop("poll", None)
        thread = Thread.objects.create(
            author=self.context["request"].user,
            **validated_data,
        )
        if tag_ids:
            thread.tags.set(tag_ids)
            ThreadTag.objects.filter(pk__in=[t.pk for t in tag_ids]).update(
                usage_count=models.F("usage_count") + 1
            )

        if poll_data:
            options = poll_data.pop("options")
            poll = ThreadPoll.objects.create(thread=thread, **poll_data)
            for idx, option_text in enumerate(options):
                PollOption.objects.create(poll=poll, text=option_text, order=idx)

        return thread


class PollVoteSerializer(serializers.Serializer):
    """Serializer for voting on a poll."""

    option_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
    )
