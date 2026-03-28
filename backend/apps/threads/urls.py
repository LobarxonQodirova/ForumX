"""URL configuration for threads app."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"threads", views.ThreadViewSet, basename="thread")
router.register(r"tags", views.ThreadTagViewSet, basename="tag")

app_name = "threads"

urlpatterns = [
    path("", include(router.urls)),
]
