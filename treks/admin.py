from django.contrib import admin

from .models import Review, Trek


@admin.register(Trek)
class TrekAdmin(admin.ModelAdmin):
    list_display = ("name", "region", "difficulty", "duration_days", "max_altitude_m", "created_at")
    list_filter = ("region", "difficulty")
    search_fields = ("name", "region", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("trek", "user", "rating", "created_at")
    list_filter = ("rating", "trek")
    search_fields = ("trek__name", "user__username", "comment")
