"""URL configuration for moderation app."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"moderation/actions", views.ModerationActionViewSet, basename="moderation-action")
router.register(r"moderation/bans", views.BanViewSet, basename="ban")
router.register(r"moderation/warnings", views.WarningViewSet, basename="warning")
router.register(r"moderation/reports", views.ReportQueueViewSet, basename="report-queue")

app_name = "moderation"

urlpatterns = [
    path("", include(router.urls)),
]
