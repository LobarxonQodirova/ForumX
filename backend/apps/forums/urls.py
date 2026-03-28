"""URL configuration for forums app."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"categories", views.ForumCategoryViewSet, basename="category")
router.register(r"forums", views.ForumViewSet, basename="forum")

app_name = "forums"

urlpatterns = [
    path("", include(router.urls)),
]
