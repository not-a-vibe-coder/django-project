import json

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.db.models import F
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .models import ShortLink

_validate_url = URLValidator(schemes=["http", "https"])


def _clean_url(raw):
    """Validate and normalize an incoming URL. Raises ValueError if invalid."""
    if not isinstance(raw, str):
        raise ValueError("url must be a string")
    url = raw.strip()
    if not url:
        raise ValueError("url is required")
    try:
        _validate_url(url)
    except ValidationError:
        raise ValueError("Invalid URL. Must be a valid http(s) URL.")
    return url


def index(request):
    """Small frontend page where a user can paste a URL and get a short link."""
    return render(request, "shortener/index.html")


@csrf_exempt
@require_POST
def create_short_link(request):
    """POST /short-links — body: {"url": "..."} -> 201 with the new short link."""
    try:
        payload = json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Request body must be valid JSON."}, status=400)

    raw_url = payload.get("url")
    try:
        url = _clean_url(raw_url)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    link = ShortLink.create_for_url(url)
    return JsonResponse(link.to_dict(request), status=201)


@require_GET
def follow_short_link(request, slug):
    """GET /short-links/{slug} — counts a click and redirects to the target."""
    # F() makes the increment atomic at the DB level for accurate counting.
    updated = ShortLink.objects.filter(slug=slug).update(clicks=F("clicks") + 1)
    if not updated:
        return JsonResponse({"error": "Short link not found."}, status=404)
    link = ShortLink.objects.get(slug=slug)
    return HttpResponseRedirect(link.target_url)


@require_GET
def stats(request, slug):
    """GET /stats/{slug} — returns click stats for a short link."""
    try:
        link = ShortLink.objects.get(slug=slug)
    except ShortLink.DoesNotExist:
        return JsonResponse({"error": "Short link not found."}, status=404)
    return JsonResponse(link.to_dict(request), status=200)
