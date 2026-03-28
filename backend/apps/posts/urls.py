"""URL configuration for posts app."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"posts", views.PostViewSet, basename="post")

app_name = "posts"

urlpatterns = [
    path("", include(router.urls)),
]
