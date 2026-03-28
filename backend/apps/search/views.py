"""Views for search app."""

from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import search_content, suggest_autocomplete


class SearchView(APIView):
    """Full-text search across threads, posts, and users."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        query = request.query_params.get("q", "").strip()
        if not query or len(query) < 2:
            return Response(
                {"error": "Search query must be at least 2 characters."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        content_type = request.query_params.get("type", "all")
        if content_type not in ("all", "threads", "posts", "users"):
            content_type = "all"

        page = max(int(request.query_params.get("page", 1)), 1)
        page_size = min(int(request.query_params.get("page_size", 20)), 100)

        results = search_content(
            query=query,
            content_type=content_type,
            page=page,
            page_size=page_size,
        )

        return Response(
            {
                "query": query,
                "type": content_type,
                "page": page,
                "page_size": page_size,
                **results,
            }
        )


class SearchSuggestView(APIView):
    """Autocomplete suggestions for search."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        query = request.query_params.get("q", "").strip()
        if not query or len(query) < 2:
            return Response({"suggestions": []})

        suggestions = suggest_autocomplete(query)
        return Response({"suggestions": suggestions})
