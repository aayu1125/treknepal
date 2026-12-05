from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from .utils import unique_slug


class Trek(models.Model):
    DIFFICULTY = [("easy", "Easy"), ("moderate", "Moderate"), ("hard", "Hard")]

    name = models.CharField(max_length=150)
    slug = models.SlugField(unique=True, blank=True)
    region = models.CharField(max_length=100)  # e.g. Annapurna, Everest, Langtang
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY)
    duration_days = models.PositiveIntegerField()
    max_altitude_m = models.PositiveIntegerField()
    best_season = models.CharField(max_length=100)
    description = models.TextField()
    cover_image = models.ImageField(upload_to="treks/", blank=True)
    latitude = models.FloatField(null=True, blank=True, help_text="Main destination, shown on the map")
    longitude = models.FloatField(null=True, blank=True)
    video_url = models.URLField(blank=True, help_text="YouTube link (optional)")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Review(models.Model):
    trek = models.ForeignKey(Trek, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ["trek", "user"]  # one review per user per trek

    def __str__(self):
        return f"{self.user} - {self.trek} ({self.rating}/5)"
