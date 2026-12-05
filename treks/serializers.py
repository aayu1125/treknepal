from rest_framework import serializers

from .models import Review, Trek


class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source="user.username")

    class Meta:
        model = Review
        fields = ["id", "user", "rating", "comment", "created_at"]
        read_only_fields = ["created_at"]


class TrekSerializer(serializers.ModelSerializer):
    average_rating = serializers.SerializerMethodField()
    review_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Trek
        fields = [
            "name", "slug", "region", "difficulty", "duration_days",
            "max_altitude_m", "best_season", "description", "cover_image",
            "latitude", "longitude", "video_url", "average_rating", "review_count",
        ]
        read_only_fields = ["slug"]

    def get_average_rating(self, obj):
        # `average_rating` is annotated in the view; 0 means "no reviews yet".
        return round(getattr(obj, "average_rating", 0) or 0, 1)
