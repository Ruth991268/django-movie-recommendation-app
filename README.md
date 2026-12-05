# RJ Cinema

A Django film guide with a curated collection, favorites, audience reviews and explainable recommendations. Start at the homepage, open **Arrival** and follow **Watch next**. Sign in and save a title to get a suggestion from your favorites.

## Watch full films

Choose **Watch full films** on the homepage to play Big Buck Bunny or Sintel inside the app. Both use official Blender channel embeds with fullscreen controls and a direct YouTube fallback. Playback needs internet access but no API key.

## How recommendations work

The ten-film collection includes editorial genre tags. For a selected film the app counts shared tags and recommends the closest match, breaking ties by collection order. Favorites start with the most recently saved eligible film and exclude movies already saved. Audience rankings use average user review scores. Optional OMDb search extends the catalog beyond the collection.

## Run locally on Windows

From the project folder, run these commands in PowerShell using Python 3.12.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(64))"
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8000/. An OMDb key is optional. To enable live search, set OMDB_API_KEY in the same shell before starting the server. Keep keys local. To use the same Django key across sessions, store it in an ignored .env file.

## Verification

Run `python manage.py test` and `python manage.py check`. Review endpoints are under `/api/reviews/`. Public visitors can read reviews. Authors can update and delete their reviews.

## Hosting

Gunicorn entry point: `gunicorn movierec.wsgi:application`. Set DJANGO_SECRET_KEY, DEBUG=False and DJANGO_ALLOWED_HOSTS. Apply migrations, collect static files and configure HTTPS. SQLite requires a persistent volume. Rotate keys previously committed to repository history and start with a fresh database before publishing.
