# Music Streaming App

![tests](https://github.com/VakaruGIT/Music-Streaming-App/actions/workflows/tests.yml/badge.svg)

A music streaming web app built with Django. Listeners play tracks in the browser and build playlists; artists upload and manage their own music.

by Andrei-Flavius Văcaru

## Features

- **Accounts:** register as a listener or an artist, log in and out, edit your profile
- **Music:** play any track in the browser, search by title, artist or genre
- **Uploads:** artists upload `mp3`, `wav`, `ogg`, `flac` or `m4a` files and can edit or delete only their own tracks
- **Playlists:** create, rename and delete playlists, add and remove tracks; playlists are private to their owner
- **Admin:** Django admin for users, tracks and playlists

## Tech stack

- Python 3.12, Django 5.2 (LTS), SQLite
- Django templates with Bootstrap 5
- Gunicorn and WhiteNoise in a Docker image
- Django test suite on GitHub Actions, plus a Docker build check

## Project structure

```
config/        settings, root URLs, WSGI/ASGI
accounts/      custom User model, registration, login, profile, seed_demo command
music/         tracks: list, search, upload, edit, delete
playlists/     playlists and their tracks
common/        shared form styling and test helpers
templates/     base layout with navbar, per-app templates, partials
```

## Run with Docker

```bash
docker compose up --build
docker compose exec web python manage.py seed_demo   # optional: demo accounts
```

Open http://localhost:8000. The database and uploaded audio live in the `app-data` volume, so they survive restarts. Copy `.env.example` to `.env` to set your own secret key.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo       # optional: demo accounts
python manage.py runserver
```

Open http://127.0.0.1:8000.

### Demo accounts (created by `seed_demo`)

| Username | Password | Role |
|---|---|---|
| `admin` | `admin` | superuser |
| `user`, `user2` | `userpassword` | listener |
| `artist`, `artist2` | `artistpassword` | artist |

These are for local use only. Log in as an artist and upload your own audio files to try the player.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_DEBUG` | `True` (`False` in Docker) | Debug mode |
| `DJANGO_SECRET_KEY` | dev-only key | **Required** when debug is off |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated host names |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | empty | Full origins, e.g. `https://my-app.fly.dev` |
| `DJANGO_HTTPS` | `False` | Secure cookies, HSTS and HTTPS redirect behind a proxy |
| `DJANGO_DB_PATH` | `./db.sqlite3` | SQLite file location |
| `DJANGO_MEDIA_ROOT` | `./media` | Where uploaded audio is stored |
| `DJANGO_SERVE_MEDIA` | same as debug | Let Django serve uploaded audio (fine for a single-container demo) |

## Tests

```bash
python manage.py test
```

The suite covers registration and login, profile editing, uploads and file validation, search, and access control: anonymous users are redirected to login, artists cannot touch other artists' tracks, playlists are invisible to other users, and every delete action requires POST.
