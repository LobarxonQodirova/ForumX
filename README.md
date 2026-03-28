# ForumX - Community Discussion Platform

A production-grade community forum platform inspired by Reddit and Discourse, built with Django, Django REST Framework, React, PostgreSQL, Redis, Celery, and Elasticsearch.

## Features

- **User Accounts & Profiles** - Registration, authentication (JWT), customizable profiles, avatar uploads
- **Categories & Subcategories** - Organized discussion areas with descriptions, icons, and moderator assignments
- **Threads & Posts** - Create discussion threads with rich text, nested replies, and edit history
- **Voting System** - Upvote/downvote on threads and posts with real-time score calculation
- **Karma & Reputation** - Earn karma through community contributions; reputation levels unlock privileges
- **User Badges** - Achievement badges awarded automatically or by moderators
- **Moderation Tools** - Full moderation suite: ban users, lock/pin threads, review reports, action logs
- **Tags & Filtering** - Tag threads for easy discovery; filter by tag, category, date, popularity
- **Search** - Full-text search powered by Elasticsearch with autocomplete and highlighting
- **Bookmarks** - Save threads for later reading
- **Trending Topics** - Algorithm-driven trending threads based on votes, views, and recency
- **Notifications** - Real-time notifications for replies, mentions, votes, and moderation actions
- **Leaderboard** - Top contributors ranked by karma and reputation

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend API | Django 5.0 + Django REST Framework |
| Frontend | React 18 + Redux Toolkit |
| Database | PostgreSQL 16 |
| Cache / Broker | Redis 7 |
| Task Queue | Celery 5 |
| Search Engine | Elasticsearch 8 |
| Reverse Proxy | Nginx |
| Containerization | Docker + Docker Compose |

## Architecture

```
Client (React SPA)
    |
  Nginx (reverse proxy, static files)
    |
  Django/Gunicorn (REST API)
    |
  +--- PostgreSQL (primary data store)
  +--- Redis (caching, Celery broker, sessions)
  +--- Celery Workers (async tasks: notifications, search indexing, karma calc)
  +--- Elasticsearch (full-text search)
```

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Git

### Setup

1. Clone the repository:
```bash
git clone https://github.com/your-org/forumx.git
cd forumx
```

2. Copy the environment file:
```bash
cp .env.example .env
```

3. Edit `.env` with your settings (the defaults work for local development).

4. Build and start all services:
```bash
docker-compose up --build
```

5. Run database migrations:
```bash
docker-compose exec backend python manage.py migrate
```

6. Create a superuser:
```bash
docker-compose exec backend python manage.py createsuperuser
```

7. Create the Elasticsearch index:
```bash
docker-compose exec backend python manage.py search_index --rebuild
```

8. Access the application:
   - Frontend: http://localhost
   - API: http://localhost/api/
   - Admin: http://localhost/api/admin/
   - API Docs: http://localhost/api/docs/

## Development

### Backend (Django)

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Frontend (React)

```bash
cd frontend
npm install
npm start
```

### Running Tests

```bash
# Backend
docker-compose exec backend python manage.py test

# Frontend
docker-compose exec frontend npm test
```

### Celery Workers

```bash
celery -A config worker -l info
celery -A config beat -l info
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/register/` | POST | User registration |
| `/api/auth/login/` | POST | JWT token obtain |
| `/api/auth/refresh/` | POST | JWT token refresh |
| `/api/users/me/` | GET/PATCH | Current user profile |
| `/api/categories/` | GET | List categories |
| `/api/threads/` | GET/POST | List/create threads |
| `/api/threads/{id}/` | GET/PATCH/DELETE | Thread detail |
| `/api/threads/{id}/bookmark/` | POST | Toggle bookmark |
| `/api/threads/trending/` | GET | Trending threads |
| `/api/posts/` | GET/POST | List/create posts |
| `/api/posts/{id}/vote/` | POST | Vote on a post |
| `/api/search/` | GET | Search threads/posts |
| `/api/moderation/reports/` | GET/POST | Report queue |
| `/api/notifications/` | GET | User notifications |
| `/api/leaderboard/` | GET | Karma leaderboard |

## Environment Variables

See `.env.example` for all available configuration options.

## Deployment

For production deployment:

1. Set `DEBUG=False` in `.env`
2. Set a strong `SECRET_KEY`
3. Configure `ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS`
4. Set up SSL certificates and update Nginx config
5. Use managed database and Redis services
6. Configure proper Elasticsearch cluster

## License

MIT License. See LICENSE file for details.
