"""Custom permissions for accounts app."""

from rest_framework import permissions


class IsAccountOwner(permissions.BasePermission):
    """Allow access only to the owner of the account."""

    def has_object_permission(self, request, view, obj):
        return obj == request.user


class IsModeratorOrAdmin(permissions.BasePermission):
    """Allow access only to moderators or admins."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.is_staff or request.user.is_moderator


class IsAdminUser(permissions.BasePermission):
    """Allow access only to admin users."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.is_staff


class IsNotBanned(permissions.BasePermission):
    """Deny access to banned users for write operations."""

    message = "Your account has been banned."

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        if not request.user or not request.user.is_authenticated:
            return True
        return not request.user.is_active_ban


class HasMinimumKarma(permissions.BasePermission):
    """Require a minimum karma level for certain actions."""

    min_karma = 0

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        if not request.user or not request.user.is_authenticated:
            return False
        profile = getattr(request.user, "profile", None)
        if profile is None:
            return False
        return profile.karma >= self.min_karma


class CanDownvote(HasMinimumKarma):
    """Permission to downvote requires minimum karma."""

    min_karma = 50
    message = "You need at least 50 karma to downvote."


class CanCreateTag(HasMinimumKarma):
    """Permission to create tags requires minimum karma."""

    min_karma = 150
    message = "You need at least 150 karma to create tags."
