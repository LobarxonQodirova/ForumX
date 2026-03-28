"""Views for reputation app."""

from django.contrib.auth import get_user_model
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.models import Reputation, UserBadge

from .models import Achievement, UserAchievement
from .serializers import (
    AchievementSerializer,
    ReputationHistorySerializer,
    ReputationSummarySerializer,
    UserAchievementSerializer,
    UserBadgeDetailSerializer,
)

User = get_user_model()


class ReputationViewSet(viewsets.ViewSet):
    """ViewSet for reputation-related endpoints."""

    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=["get"], url_path="summary/(?P<username>[^/.]+)")
    def summary(self, request, username=None):
        """Get a user's complete reputation summary."""
        try:
            user = User.objects.select_related("profile").get(username=username)
        except User.DoesNotExist:
            return Response({"error": "User not found."}, status=404)

        profile = user.profile
        recent = Reputation.objects.filter(user=user)[:10]

        data = {
            "username": user.username,
            "karma": profile.karma,
            "reputation_level": profile.reputation_level,
            "total_upvotes": profile.upvotes_received,
            "total_downvotes": profile.downvotes_received,
            "badge_count": UserBadge.objects.filter(user=user).count(),
            "achievement_count": UserAchievement.objects.filter(user=user).count(),
            "recent_history": ReputationHistorySerializer(recent, many=True).data,
        }
        return Response(data)

    @action(detail=False, methods=["get"], url_path="history/(?P<username>[^/.]+)")
    def history(self, request, username=None):
        """Get paginated reputation history for a user."""
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({"error": "User not found."}, status=404)

        rep_type = request.query_params.get("type")
        qs = Reputation.objects.filter(user=user)
        if rep_type:
            qs = qs.filter(reputation_type=rep_type)

        page_size = min(int(request.query_params.get("page_size", 20)), 100)
        page = int(request.query_params.get("page", 1))
        start = (page - 1) * page_size
        end = start + page_size

        entries = qs[start:end]
        total = qs.count()

        return Response(
            {
                "total": total,
                "page": page,
                "page_size": page_size,
                "results": ReputationHistorySerializer(entries, many=True).data,
            }
        )

    @action(detail=False, methods=["get"], url_path="badges/(?P<username>[^/.]+)")
    def user_badges(self, request, username=None):
        """Get all badges earned by a user."""
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({"error": "User not found."}, status=404)

        badges = UserBadge.objects.filter(user=user).select_related("badge")
        serializer = UserBadgeDetailSerializer(badges, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path="achievements/(?P<username>[^/.]+)")
    def user_achievements(self, request, username=None):
        """Get all achievements unlocked by a user."""
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({"error": "User not found."}, status=404)

        achievements = UserAchievement.objects.filter(user=user).select_related(
            "achievement"
        )
        serializer = UserAchievementSerializer(achievements, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def leaderboard(self, request):
        """Karma leaderboard."""
        from apps.accounts.models import UserProfile

        limit = min(int(request.query_params.get("limit", 25)), 100)
        profiles = (
            UserProfile.objects.select_related("user")
            .filter(user__is_active=True)
            .order_by("-karma")[:limit]
        )

        data = [
            {
                "rank": idx + 1,
                "username": p.user.username,
                "karma": p.karma,
                "reputation_level": p.reputation_level,
                "posts_count": p.posts_count,
                "best_answers_count": p.best_answers_count,
            }
            for idx, p in enumerate(profiles)
        ]
        return Response(data)


class AchievementViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing available achievements."""

    queryset = Achievement.objects.filter(is_active=True)
    serializer_class = AchievementSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"
