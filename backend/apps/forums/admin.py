"""Admin configuration for forums app."""

from django.contrib import admin

from .models import Forum, ForumCategory, ForumPermission


class ForumInline(admin.TabularInline):
    model = Forum
    extra = 0
    fields = ["name", "slug", "order", "is_active", "is_locked"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ForumCategory)
class ForumCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "order", "is_active", "created_at"]
    list_editable = ["order", "is_active"]
    list_filter = ["is_active"]
    search_fields = ["name", "description"]
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ForumInline]


class ForumPermissionInline(admin.TabularInline):
    model = ForumPermission
    extra = 0


@admin.register(Forum)
class ForumAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "category",
        "thread_count",
        "post_count",
        "is_active",
        "is_locked",
        "order",
    ]
    list_editable = ["order", "is_active", "is_locked"]
    list_filter = ["category", "is_active", "is_locked"]
    search_fields = ["name", "description"]
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ["moderators"]
    inlines = [ForumPermissionInline]
    readonly_fields = ["thread_count", "post_count", "last_post_at", "last_post_by"]


@admin.register(ForumPermission)
class ForumPermissionAdmin(admin.ModelAdmin):
    list_display = ["forum", "permission_type", "min_karma", "is_restricted"]
    list_filter = ["permission_type", "is_restricted"]
    filter_horizontal = ["allowed_users"]
