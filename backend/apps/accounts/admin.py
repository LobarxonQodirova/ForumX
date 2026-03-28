"""Admin configuration for accounts app."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Badge, Reputation, User, UserBadge, UserProfile


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = "Profile"
    fk_name = "user"


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom admin for the User model."""

    inlines = [UserProfileInline]
    list_display = [
        "username",
        "email",
        "is_moderator",
        "is_banned",
        "is_staff",
        "date_joined",
    ]
    list_filter = [
        "is_moderator",
        "is_banned",
        "is_staff",
        "is_active",
        "email_verified",
    ]
    search_fields = ["username", "email"]
    ordering = ["-date_joined"]

    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "ForumX Fields",
            {
                "fields": (
                    "bio",
                    "avatar",
                    "website",
                    "location",
                    "is_moderator",
                    "is_banned",
                    "ban_reason",
                    "ban_expires",
                    "email_verified",
                    "last_seen",
                ),
            },
        ),
    )


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ["name", "tier", "is_automatic", "karma_bonus", "created_at"]
    list_filter = ["tier", "is_automatic"]
    search_fields = ["name", "description"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ["user", "badge", "awarded_by", "awarded_at"]
    list_filter = ["badge__tier"]
    search_fields = ["user__username", "badge__name"]
    raw_id_fields = ["user", "badge", "awarded_by"]


@admin.register(Reputation)
class ReputationAdmin(admin.ModelAdmin):
    list_display = ["user", "reputation_type", "amount", "description", "created_at"]
    list_filter = ["reputation_type"]
    search_fields = ["user__username", "description"]
    raw_id_fields = ["user", "source_thread", "source_post"]
    date_hierarchy = "created_at"
