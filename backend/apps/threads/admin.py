"""Admin configuration for threads app."""

from django.contrib import admin

from .models import (
    PollOption,
    PollVote,
    Thread,
    ThreadPoll,
    ThreadSubscription,
    ThreadTag,
)


@admin.register(ThreadTag)
class ThreadTagAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "color", "usage_count", "created_by", "created_at"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ["usage_count"]


class PollOptionInline(admin.TabularInline):
    model = PollOption
    extra = 0
    readonly_fields = ["vote_count"]


class ThreadPollInline(admin.StackedInline):
    model = ThreadPoll
    can_delete = True
    extra = 0


@admin.register(Thread)
class ThreadAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "forum",
        "author",
        "status",
        "is_pinned",
        "is_hidden",
        "view_count",
        "reply_count",
        "score",
        "created_at",
    ]
    list_filter = ["status", "is_pinned", "is_featured", "is_hidden", "forum"]
    search_fields = ["title", "content", "author__username"]
    prepopulated_fields = {"slug": ("title",)}
    raw_id_fields = ["author", "last_reply_by"]
    filter_horizontal = ["tags"]
    inlines = [ThreadPollInline]
    readonly_fields = [
        "view_count",
        "reply_count",
        "upvote_count",
        "downvote_count",
        "score",
        "trending_score",
    ]
    date_hierarchy = "created_at"


@admin.register(ThreadPoll)
class ThreadPollAdmin(admin.ModelAdmin):
    list_display = ["question", "thread", "allow_multiple", "total_votes", "closes_at"]
    inlines = [PollOptionInline]
    readonly_fields = ["total_votes"]


@admin.register(ThreadSubscription)
class ThreadSubscriptionAdmin(admin.ModelAdmin):
    list_display = ["user", "thread", "created_at"]
    raw_id_fields = ["user", "thread"]
