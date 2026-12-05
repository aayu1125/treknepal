from django.db.models import Count, Q
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from treks.permissions import IsOwnerOrReadOnly, IsStaffOrReadOnly

from .models import Category, Comment, Post
from .serializers import (
    CategorySerializer,
    CommentSerializer,
    PostDetailSerializer,
    PostListSerializer,
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    pagination_class = None  # the list is short; return all of it
    lookup_field = "slug"


class PostViewSet(viewsets.ModelViewSet):
    """Published posts for everyone. Staff also see drafts and can write."""

    permission_classes = [IsStaffOrReadOnly]
    lookup_field = "slug"
    search_fields = ["title", "excerpt", "body", "tags"]
    ordering_fields = ["published_at", "title"]

    def get_queryset(self):
        queryset = (
            Post.objects.select_related("category", "author", "related_trek")
            .annotate(comment_count=Count("comments", filter=Q(comments__is_approved=True)))
            .order_by("-published_at", "-id")
        )
        # Visitors only see published posts. Staff also see drafts.
        user = self.request.user
        if not (user and user.is_staff):
            queryset = queryset.filter(status=Post.PUBLISHED)

        # Optional filters: /api/v1/posts/?category=trek-planning&trek=poon-hill-trek
        category = self.request.query_params.get("category")
        trek = self.request.query_params.get("trek")
        if category:
            queryset = queryset.filter(category__slug=category)
        if trek:
            queryset = queryset.filter(related_trek__slug=trek)
        return queryset

    def get_serializer_class(self):
        return PostListSerializer if self.action == "list" else PostDetailSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=True, methods=["get", "post"], permission_classes=[IsAuthenticatedOrReadOnly],
            serializer_class=CommentSerializer)
    def comments(self, request, slug=None):
        """GET: approved comments. POST: add a comment (shown after staff approve it)."""
        post = self.get_object()

        if request.method == "GET":
            queryset = post.comments.filter(is_approved=True).select_related("user")
            page = self.paginate_queryset(queryset)
            return self.get_paginated_response(CommentSerializer(page, many=True).data)

        serializer = CommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(post=post, user=request.user)
        return Response(
            {**serializer.data, "detail": "Thanks! Your comment will appear once it is approved."},
            status=status.HTTP_201_CREATED,
        )


class CommentViewSet(
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Edit or delete a single comment. Only its owner (or staff) may do so."""

    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def get_queryset(self):
        queryset = Comment.objects.select_related("user")
        user = self.request.user
        if user and user.is_staff:
            return queryset
        if user and user.is_authenticated:
            return queryset.filter(Q(is_approved=True) | Q(user=user))
        return queryset.filter(is_approved=True)

    def perform_update(self, serializer):
        # An edited comment goes back to the approval queue (unless staff edit it).
        serializer.save(is_approved=True if self.request.user.is_staff else False)
