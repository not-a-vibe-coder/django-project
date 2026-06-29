import secrets
import string

from django.db import models

# Base62 alphabet — URL-safe, no special characters.
ALPHABET = string.ascii_letters + string.digits
SLUG_LENGTH = 6


def generate_slug(length: int = SLUG_LENGTH) -> str:
    """Return a random base62 slug, retried for uniqueness by the caller."""
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


class ShortLink(models.Model):
    slug = models.SlugField(max_length=16, unique=True, db_index=True)
    target_url = models.URLField(max_length=2048)
    clicks = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.slug} -> {self.target_url}"

    @classmethod
    def create_for_url(cls, target_url: str) -> "ShortLink":
        """Create a ShortLink with a guaranteed-unique slug."""
        for _ in range(10):
            slug = generate_slug()
            if not cls.objects.filter(slug=slug).exists():
                return cls.objects.create(slug=slug, target_url=target_url)
        # Extremely unlikely; widen the slug space as a fallback.
        slug = generate_slug(SLUG_LENGTH + 4)
        return cls.objects.create(slug=slug, target_url=target_url)

    def to_dict(self, request=None) -> dict:
        data = {
            "slug": self.slug,
            "target_url": self.target_url,
            "clicks": self.clicks,
            "created_at": self.created_at.isoformat(),
        }
        if request is not None:
            data["short_url"] = request.build_absolute_uri(f"/short-links/{self.slug}")
        return data
