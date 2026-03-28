"""Views for accounts app."""

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from .models import Badge, UserBadge, UserProfile
from .permissions import IsAccountOwner, IsModeratorOrAdmin
from .serializers import (
    BadgeSerializer,
    ChangePasswordSerializer,
    ReputationSerializer,
    UserBadgeSerializer,
    UserRegistrationSerializer,
    UserSerializer,
    UserUpdateSerializer,
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """User registration endpoint."""

    queryset = User.objects.all()
    permission_classes = [permissions.AllowAny]
    serializer_class = UserRegistrationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "message": "Account created successfully.",
            },
            status=status.HTTP_201_CREATED,
        )


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet for user profiles."""

    queryset = User.objects.select_related("profile").filter(is_active=True)
    serializer_class = UserSerializer
    lookup_field = "username"
    http_method_names = ["get", "patch", "head", "options"]

    def get_serializer_class(self):
        if self.action in ("partial_update", "update"):
            return UserUpdateSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action in ("partial_update", "update"):
            return [permissions.IsAuthenticated(), IsAccountOwner()]
        return [permissions.AllowAny()]

    @action(detail=False, methods=["get", "patch"], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        """Get or update the current user's profile."""
        user = request.user
        user.last_seen = timezone.now()
        user.save(update_fields=["last_seen"])

        if request.method == "PATCH":
            serializer = UserUpdateSerializer(user, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)

        serializer = UserSerializer(user)
        return Response(serializer.data)

    @action(detail=False, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def change_password(self, request):
        """Change the current user's password."""
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save()
        return Response({"message": "Password changed successfully."})

    @action(
        detail=False,
        methods=["post"],
        permission_classes=[permissions.IsAuthenticated],
        parser_classes=[MultiPartParser, FormParser],
    )
    def avatar(self, request):
        """Upload or update user avatar."""
        if "avatar" not in request.FILES:
            return Response(
                {"error": "No avatar file provided."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.avatar = request.FILES["avatar"]
        request.user.save(update_fields=["avatar"])
        return Response({"avatar": request.user.avatar.url})

    @action(detail=True, methods=["get"])
    def badges(self, request, username=None):
        """Get badges for a specific user."""
        user = self.get_object()
        earned_badges = UserBadge.objects.filter(user=user).select_related("badge", "awarded_by")
        serializer = UserBadgeSerializer(earned_badges, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def reputation_history(self, request, username=None):
        """Get reputation history for a specific user."""
        user = self.get_object()
        history = user.reputation_history.all()[:50]
        serializer = ReputationSerializer(history, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def leaderboard(self, request):
        """Get karma leaderboard."""
        top_users = (
            UserProfile.objects.select_related("user")
            .order_by("-karma")[:25]
        )
        data = [
            {
                "rank": idx + 1,
                "username": profile.user.username,
                "avatar": profile.user.avatar.url if profile.user.avatar else None,
                "karma": profile.karma,
                "reputation_level": profile.reputation_level,
                "threads_count": profile.threads_count,
                "posts_count": profile.posts_count,
                "best_answers_count": profile.best_answers_count,
            }
            for idx, profile in enumerate(top_users)
        ]
        return Response(data)


class BadgeViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing badges."""

    queryset = Badge.objects.all()
    serializer_class = BadgeSerializer
    lookup_field = "slug"

    @action(detail=True, methods=["post"], permission_classes=[IsModeratorOrAdmin])
    def award(self, request, slug=None):
        """Award a badge to a user (moderator/admin only)."""
        badge = self.get_object()
        username = request.data.get("username")
        reason = request.data.get("reason", "")

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response(
                {"error": "User not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if UserBadge.objects.filter(user=user, badge=badge).exists():
            return Response(
                {"error": "User already has this badge."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        UserBadge.objects.create(
            user=user,
            badge=badge,
            awarded_by=request.user,
            reason=reason,
        )

        if badge.karma_bonus:
            user.profile.update_karma(badge.karma_bonus)

        return Response(
            {"message": f"Badge '{badge.name}' awarded to {username}."},
            status=status.HTTP_201_CREATED,
        )
