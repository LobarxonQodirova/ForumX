"""Views for moderation app."""

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import IsModeratorOrAdmin

from .models import Ban, ModerationAction, ReportQueue, Warning
from .serializers import (
    BanCreateSerializer,
    BanSerializer,
    ModerationActionSerializer,
    ReportQueueActionSerializer,
    ReportQueueSerializer,
    WarningCreateSerializer,
    WarningSerializer,
)
from .services import ModerationService

User = get_user_model()


class ModerationActionViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing moderation action logs."""

    queryset = ModerationAction.objects.select_related(
        "moderator", "target_user"
    ).all()
    serializer_class = ModerationActionSerializer
    permission_classes = [permissions.IsAuthenticated, IsModeratorOrAdmin]

    def get_queryset(self):
        qs = super().get_queryset()
        action_type = self.request.query_params.get("action_type")
        if action_type:
            qs = qs.filter(action_type=action_type)
        moderator = self.request.query_params.get("moderator")
        if moderator:
            qs = qs.filter(moderator__username=moderator)
        return qs


class BanViewSet(viewsets.ModelViewSet):
    """ViewSet for managing user bans."""

    queryset = Ban.objects.select_related("user", "banned_by").all()
    permission_classes = [permissions.IsAuthenticated, IsModeratorOrAdmin]
    http_method_names = ["get", "post", "head", "options"]

    def get_serializer_class(self):
        if self.action == "create":
            return BanCreateSerializer
        return BanSerializer

    def create(self, request, *args, **kwargs):
        serializer = BanCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = ModerationService()
        ban = service.ban_user(
            moderator=request.user,
            username=serializer.validated_data["username"],
            ban_type=serializer.validated_data["ban_type"],
            reason=serializer.validated_data["reason"],
            duration_hours=serializer.validated_data.get("duration_hours"),
        )

        return Response(
            BanSerializer(ban).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"])
    def unban(self, request, pk=None):
        """Lift a ban on a user."""
        ban = self.get_object()
        reason = request.data.get("reason", "")

        service = ModerationService()
        service.unban_user(
            moderator=request.user,
            ban=ban,
            reason=reason,
        )

        return Response(BanSerializer(ban).data)


class WarningViewSet(viewsets.ModelViewSet):
    """ViewSet for managing user warnings."""

    queryset = Warning.objects.select_related("user", "issued_by").all()
    permission_classes = [permissions.IsAuthenticated, IsModeratorOrAdmin]
    http_method_names = ["get", "post", "head", "options"]

    def get_serializer_class(self):
        if self.action == "create":
            return WarningCreateSerializer
        return WarningSerializer

    def create(self, request, *args, **kwargs):
        serializer = WarningCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = ModerationService()
        warning = service.warn_user(
            moderator=request.user,
            username=serializer.validated_data["username"],
            reason=serializer.validated_data["reason"],
            related_post_id=serializer.validated_data.get("related_post"),
            related_thread_id=serializer.validated_data.get("related_thread"),
        )

        return Response(
            WarningSerializer(warning).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def acknowledge(self, request, pk=None):
        """User acknowledges a warning."""
        warning = self.get_object()
        if warning.user != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        warning.is_acknowledged = True
        warning.acknowledged_at = timezone.now()
        warning.save(update_fields=["is_acknowledged", "acknowledged_at"])
        return Response(WarningSerializer(warning).data)


class ReportQueueViewSet(viewsets.ModelViewSet):
    """ViewSet for the moderation report queue."""

    queryset = ReportQueue.objects.select_related(
        "reported_user", "assigned_to", "reported_post", "reported_thread"
    ).all()
    serializer_class = ReportQueueSerializer
    permission_classes = [permissions.IsAuthenticated, IsModeratorOrAdmin]
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        qs = super().get_queryset()
        queue_status = self.request.query_params.get("status", "open")
        if queue_status:
            qs = qs.filter(status=queue_status)
        priority = self.request.query_params.get("priority")
        if priority:
            qs = qs.filter(priority=priority)
        return qs

    @action(detail=True, methods=["post"])
    def take_action(self, request, pk=None):
        """Take action on a report queue item."""
        report = self.get_object()
        serializer = ReportQueueActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = ModerationService()
        service.handle_report(
            moderator=request.user,
            report=report,
            action=serializer.validated_data["action"],
            resolution=serializer.validated_data.get("resolution", ""),
            assign_to_username=serializer.validated_data.get("assign_to"),
        )

        report.refresh_from_db()
        return Response(ReportQueueSerializer(report).data)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        """Get moderation queue statistics."""
        return Response(
            {
                "open": ReportQueue.objects.filter(status="open").count(),
                "in_review": ReportQueue.objects.filter(status="in_review").count(),
                "resolved_today": ReportQueue.objects.filter(
                    status="resolved",
                    updated_at__date=timezone.now().date(),
                ).count(),
                "total_bans_active": Ban.objects.filter(is_active=True).count(),
            }
        )
