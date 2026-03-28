"""Search services using Elasticsearch for indexing and querying."""

import logging

from django.conf import settings
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import ConnectionError as ESConnectionError
from elasticsearch.exceptions import NotFoundError

logger = logging.getLogger(__name__)

THREAD_INDEX = "forumx_threads"
POST_INDEX = "forumx_posts"
USER_INDEX = "forumx_users"


def get_es_client():
    """Get an Elasticsearch client instance."""
    hosts = settings.ELASTICSEARCH_DSL.get("default", {}).get(
        "hosts", "http://localhost:9200"
    )
    if isinstance(hosts, str):
        hosts = [hosts]
    return Elasticsearch(hosts=hosts)


def create_indices():
    """Create Elasticsearch indices with mappings."""
    es = get_es_client()

    thread_mapping = {
        "mappings": {
            "properties": {
                "title": {"type": "text", "analyzer": "standard", "boost": 2.0},
                "content": {"type": "text", "analyzer": "standard"},
                "author_username": {"type": "keyword"},
                "forum_name": {"type": "keyword"},
                "forum_slug": {"type": "keyword"},
                "tags": {"type": "keyword"},
                "status": {"type": "keyword"},
                "score": {"type": "integer"},
                "view_count": {"type": "integer"},
                "reply_count": {"type": "integer"},
                "created_at": {"type": "date"},
                "is_pinned": {"type": "boolean"},
            }
        }
    }

    post_mapping = {
        "mappings": {
            "properties": {
                "content": {"type": "text", "analyzer": "standard"},
                "author_username": {"type": "keyword"},
                "thread_title": {"type": "text"},
                "thread_slug": {"type": "keyword"},
                "score": {"type": "integer"},
                "is_best_answer": {"type": "boolean"},
                "created_at": {"type": "date"},
            }
        }
    }

    user_mapping = {
        "mappings": {
            "properties": {
                "username": {"type": "text", "fields": {"raw": {"type": "keyword"}}},
                "bio": {"type": "text"},
                "karma": {"type": "integer"},
                "reputation_level": {"type": "keyword"},
                "posts_count": {"type": "integer"},
                "date_joined": {"type": "date"},
            }
        }
    }

    for index, mapping in [
        (THREAD_INDEX, thread_mapping),
        (POST_INDEX, post_mapping),
        (USER_INDEX, user_mapping),
    ]:
        try:
            if not es.indices.exists(index=index):
                es.indices.create(index=index, body=mapping)
                logger.info(f"Created index: {index}")
        except ESConnectionError:
            logger.warning(f"Could not connect to Elasticsearch to create index: {index}")


def index_thread(thread):
    """Index a thread document in Elasticsearch."""
    es = get_es_client()
    doc = {
        "title": thread.title,
        "content": thread.content,
        "author_username": thread.author.username,
        "forum_name": thread.forum.name,
        "forum_slug": thread.forum.slug,
        "tags": list(thread.tags.values_list("name", flat=True)),
        "status": thread.status,
        "score": thread.score,
        "view_count": thread.view_count,
        "reply_count": thread.reply_count,
        "created_at": thread.created_at.isoformat(),
        "is_pinned": thread.is_pinned,
    }
    try:
        es.index(index=THREAD_INDEX, id=thread.pk, document=doc)
    except ESConnectionError:
        logger.warning(f"Could not index thread {thread.pk}")


def index_post(post):
    """Index a post document in Elasticsearch."""
    es = get_es_client()
    doc = {
        "content": post.content,
        "author_username": post.author.username,
        "thread_title": post.thread.title,
        "thread_slug": post.thread.slug,
        "score": post.score,
        "is_best_answer": post.is_best_answer,
        "created_at": post.created_at.isoformat(),
    }
    try:
        es.index(index=POST_INDEX, id=post.pk, document=doc)
    except ESConnectionError:
        logger.warning(f"Could not index post {post.pk}")


def search_content(query, content_type="all", page=1, page_size=20):
    """
    Search across threads, posts, and users.

    Args:
        query: Search query string.
        content_type: 'threads', 'posts', 'users', or 'all'.
        page: Page number (1-based).
        page_size: Results per page.

    Returns:
        Dict with total count and list of results.
    """
    es = get_es_client()
    from_offset = (page - 1) * page_size
    results = {"total": 0, "threads": [], "posts": [], "users": []}

    try:
        if content_type in ("threads", "all"):
            thread_results = es.search(
                index=THREAD_INDEX,
                body={
                    "query": {
                        "multi_match": {
                            "query": query,
                            "fields": ["title^3", "content", "tags^2"],
                            "type": "best_fields",
                            "fuzziness": "AUTO",
                        }
                    },
                    "highlight": {
                        "fields": {
                            "title": {"number_of_fragments": 0},
                            "content": {"fragment_size": 200, "number_of_fragments": 2},
                        }
                    },
                    "from": from_offset,
                    "size": page_size,
                    "sort": [{"_score": "desc"}, {"created_at": "desc"}],
                },
            )
            for hit in thread_results["hits"]["hits"]:
                results["threads"].append(
                    {
                        "id": hit["_id"],
                        "score": hit["_score"],
                        "highlight": hit.get("highlight", {}),
                        **hit["_source"],
                    }
                )
            results["total"] += thread_results["hits"]["total"]["value"]

        if content_type in ("posts", "all"):
            post_results = es.search(
                index=POST_INDEX,
                body={
                    "query": {
                        "multi_match": {
                            "query": query,
                            "fields": ["content", "thread_title"],
                            "fuzziness": "AUTO",
                        }
                    },
                    "highlight": {
                        "fields": {
                            "content": {"fragment_size": 200, "number_of_fragments": 2},
                        }
                    },
                    "from": from_offset,
                    "size": page_size,
                },
            )
            for hit in post_results["hits"]["hits"]:
                results["posts"].append(
                    {
                        "id": hit["_id"],
                        "score": hit["_score"],
                        "highlight": hit.get("highlight", {}),
                        **hit["_source"],
                    }
                )
            results["total"] += post_results["hits"]["total"]["value"]

        if content_type in ("users", "all"):
            user_results = es.search(
                index=USER_INDEX,
                body={
                    "query": {
                        "multi_match": {
                            "query": query,
                            "fields": ["username^3", "bio"],
                            "fuzziness": "AUTO",
                        }
                    },
                    "from": from_offset,
                    "size": min(page_size, 10),
                },
            )
            for hit in user_results["hits"]["hits"]:
                results["users"].append(
                    {
                        "id": hit["_id"],
                        "score": hit["_score"],
                        **hit["_source"],
                    }
                )
            results["total"] += user_results["hits"]["total"]["value"]

    except (ESConnectionError, NotFoundError) as e:
        logger.error(f"Elasticsearch search error: {e}")

    return results


def suggest_autocomplete(query, max_suggestions=5):
    """Get autocomplete suggestions for a search query."""
    es = get_es_client()
    try:
        result = es.search(
            index=THREAD_INDEX,
            body={
                "query": {
                    "multi_match": {
                        "query": query,
                        "fields": ["title"],
                        "type": "phrase_prefix",
                    }
                },
                "_source": ["title", "forum_slug"],
                "size": max_suggestions,
            },
        )
        return [
            {"title": hit["_source"]["title"], "forum_slug": hit["_source"].get("forum_slug")}
            for hit in result["hits"]["hits"]
        ]
    except (ESConnectionError, NotFoundError):
        return []
