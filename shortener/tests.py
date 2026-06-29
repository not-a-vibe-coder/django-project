import json

from django.test import TestCase
from django.urls import reverse

from .models import ShortLink


class CreateShortLinkTests(TestCase):
    def _post(self, body):
        return self.client.post(
            reverse("create_short_link"),
            data=json.dumps(body),
            content_type="application/json",
        )

    def test_creates_short_link_for_valid_url(self):
        resp = self._post({"url": "https://example.com/some/path?q=1"})
        self.assertEqual(resp.status_code, 201)
        data = resp.json()
        self.assertEqual(data["target_url"], "https://example.com/some/path?q=1")
        self.assertEqual(data["clicks"], 0)
        self.assertTrue(data["slug"])
        self.assertIn("/short-links/", data["short_url"])
        self.assertEqual(ShortLink.objects.count(), 1)

    def test_rejects_invalid_url(self):
        for bad in ["not-a-url", "ftp://example.com", "javascript:alert(1)", "", "   "]:
            resp = self._post({"url": bad})
            self.assertEqual(resp.status_code, 400, msg=f"expected 400 for {bad!r}")
            self.assertIn("error", resp.json())
        self.assertEqual(ShortLink.objects.count(), 0)

    def test_rejects_missing_url_field(self):
        resp = self._post({})
        self.assertEqual(resp.status_code, 400)

    def test_rejects_malformed_json(self):
        resp = self.client.post(
            reverse("create_short_link"),
            data="{not json",
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 400)

    def test_slugs_are_unique(self):
        slugs = {self._post({"url": "https://example.com"}).json()["slug"] for _ in range(25)}
        self.assertEqual(len(slugs), 25)


class FollowAndStatsTests(TestCase):
    def setUp(self):
        self.link = ShortLink.create_for_url("https://example.com/target")

    def test_follow_redirects_to_target(self):
        resp = self.client.get(reverse("follow_short_link", args=[self.link.slug]))
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp["Location"], "https://example.com/target")

    def test_follow_counts_clicks_accurately(self):
        for _ in range(5):
            self.client.get(reverse("follow_short_link", args=[self.link.slug]))
        self.link.refresh_from_db()
        self.assertEqual(self.link.clicks, 5)

    def test_follow_unknown_slug_returns_404(self):
        resp = self.client.get(reverse("follow_short_link", args=["nope123"]))
        self.assertEqual(resp.status_code, 404)

    def test_stats_returns_click_count(self):
        for _ in range(3):
            self.client.get(reverse("follow_short_link", args=[self.link.slug]))
        resp = self.client.get(reverse("stats", args=[self.link.slug]))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["clicks"], 3)
        self.assertEqual(data["slug"], self.link.slug)
        self.assertEqual(data["target_url"], "https://example.com/target")

    def test_stats_unknown_slug_returns_404(self):
        resp = self.client.get(reverse("stats", args=["nope123"]))
        self.assertEqual(resp.status_code, 404)

    def test_stats_does_not_count_as_click(self):
        self.client.get(reverse("stats", args=[self.link.slug]))
        self.link.refresh_from_db()
        self.assertEqual(self.link.clicks, 0)
