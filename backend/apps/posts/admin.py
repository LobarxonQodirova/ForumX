"""Admin configuration for posts app."""

from django.contrib import admin

from .models import Post, PostEdit, PostReaction, PostReport


class PostEditInline(admin.TabularInline):
    model = PostEdit
    extra = 0
    readonly_fields = ["edited_by", "previous_content", "edit_reason", "created_at"]


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "author",
        "thread",
        "is_best_answer",
        "is_hidden",
        "score",
        "edit_count",
        "created_at",
    ]
    list_filter = ["is_best_answer", "is_hidden"]
    search_fields = ["content", "author__username", "thread__title"]
    raw_id_fields = ["author", "thread", "parent"]
    inlines = [PostEditInline]
    readonly_fields = ["upvote_count", "downvote_count", "score", "edit_count"]
    date_hierarchy = "created_at"


@admin.register(PostReaction)
class PostReactionAdmin(admin.ModelAdmin):
    list_display = ["user", "post", "reaction_type", "created_at"]
    list_filter = ["reaction_type"]
    raw_id_fields = ["user", "post"]


@admin.register(PostReport)
class PostReportAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "post",
        "reporter",
        "reason",
        "status",
        "reviewed_by",
        "created_at",
    ]
    list_filter = ["reason", "status"]
    search_fields = ["description", "reporter__username"]
    raw_id_fields = ["post", "reporter", "reviewed_by"]
    readonly_fields = ["reviewed_at"]
    date_hierarchy = "created_at"
