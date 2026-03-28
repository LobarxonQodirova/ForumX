"""URL configuration for reputation app."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"reputation", views.ReputationViewSet, basename="reputation")
router.register(r"achievements", views.AchievementViewSet, basename="achievement")

app_name = "reputation"

urlpatterns = [
    path("", include(router.urls)),
]
