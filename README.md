# URL Shortener API

A Django URL shortener with a small frontend. Create short links, follow them
(with accurate click counting), and read per-slug click stats.

## Setup

```bash
python -m venv venv
source venv/Scripts/activate      # Windows (Git Bash);  use venv/bin/activate on macOS/Linux
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ for the frontend.

## Endpoints

| Method | Path                  | Description                                       |
|--------|-----------------------|---------------------------------------------------|
| GET    | `/`                   | Frontend page to paste a URL and get a short link |
| POST   | `/short-links`        | Create a short link. Body: `{"url": "..."}`       |
| GET    | `/short-links/{slug}` | Redirect (302) to the target; counts one click    |
| GET    | `/stats/{slug}`       | JSON click stats for the slug                      |

### POST `/short-links`

```bash
curl -X POST http://127.0.0.1:8000/short-links \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/very/long/path"}'
```

```json
{
  "slug": "aZ3kPq",
  "target_url": "https://example.com/very/long/path",
  "clicks": 0,
  "created_at": "2026-06-29T00:00:00+00:00",
  "short_url": "http://127.0.0.1:8000/short-links/aZ3kPq"
}
```

Invalid URLs (non-http/https, malformed, empty) return `400` with `{"error": "..."}`.

### GET `/short-links/{slug}`

Returns `302` redirect to the target URL and atomically increments the click
counter. Unknown slugs return `404`.

### GET `/stats/{slug}`

```json
{ "slug": "aZ3kPq", "target_url": "https://...", "clicks": 5, "created_at": "..." }
```

Reading stats does **not** count as a click.

## Validation & accuracy notes

- URLs are validated with Django's `URLValidator` restricted to `http`/`https`.
- Click counts use an atomic `F()` DB update, so concurrent visits count correctly.
- Slugs are random base62 (6 chars) with a uniqueness retry loop.

## Tests

```bash
python manage.py test
```

Covers: valid-URL creation, invalid-URL rejection, missing/malformed bodies,
slug uniqueness, redirect behavior, click-counting accuracy, stats output, and
404s for unknown slugs.
