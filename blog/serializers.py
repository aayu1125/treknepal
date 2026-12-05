from rest_framework import serializers

from treks.models import Trek

from .models import Category, Comment, Post


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class CommentSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source="user.username")

    class Meta:
        model = Comment
        fields = ["id", "user", "body", "created_at"]
        read_only_fields = ["created_at"]


class PostListSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source="author.username")
    category = serializers.SlugRelatedField(slug_field="slug", queryset=Category.objects.all())
    category_name = serializers.ReadOnlyField(source="category.name")
    comment_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Post
        fields = [
            "title", "slug", "excerpt", "cover_image", "status", "published_at",
            "tags", "category", "category_name", "author", "comment_count",
        ]
        read_only_fields = ["slug", "published_at"]


class PostDetailSerializer(PostListSerializer):
    related_trek = serializers.SlugRelatedField(
        slug_field="slug", queryset=Trek.objects.all(), required=False, allow_null=True
    )
    related_trek_name = serializers.ReadOnlyField(source="related_trek.name")

    class Meta(PostListSerializer.Meta):
        fields = PostListSerializer.Meta.fields + ["body", "video_url", "related_trek", "related_trek_name"]
