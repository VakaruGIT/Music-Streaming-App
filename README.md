# Music Streaming App

![tests](https://github.com/VakaruGIT/Music-Streaming-App/actions/workflows/tests.yml/badge.svg)

A music streaming web app built with Django. Listeners create playlists and play tracks in the browser; artists upload and manage their own music.

by Andrei-Flavius Văcaru

## Features

**Accounts**
- Register as a listener or an artist, log in, log out
- View and edit your profile

**Music**
- Play every track in the browser
- Search by song title, artist or genre
- Artists upload tracks (`mp3`, `wav`, `ogg`, `flac`, `m4a`) and edit or delete only their own

**Playlists**
- Create, rename, edit and delete your playlists
- Add and remove tracks
- Playlists are private to their owner

## Tech stack

- Python 3.12, Django 5.2 (LTS)
- SQLite, Django templates, Bootstrap 4
- Django test suite (52 tests) running on GitHub Actions

## Run it locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo       # optional: demo accounts below
python manage.py runserver
```

Open http://127.0.0.1:8000.

### Demo accounts (created by `seed_demo`)

| Username | Password | Role |
|---|---|---|
| `admin` | `admin` | superuser |
| `user`, `user2` | `userpassword` | listener |
| `artist`, `artist2` | `artistpassword` | artist |

These are for local development only. Log in as an artist and upload your own audio files to try the player.

## Configuration

Settings come from environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_DEBUG` | `True` | Set to `False` outside local development |
| `DJANGO_SECRET_KEY` | dev-only key | **Required** when `DJANGO_DEBUG` is `False` |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated host names |

## Tests

```bash
python manage.py test
```

The suite covers models, URL routing and views, including access control: anonymous users are redirected to login, users cannot edit or delete other people's tracks or playlists, delete actions require POST, and non-audio uploads are rejected.
