from django.db.models import Avg, Count, FloatField
from django.db.models.functions import Coalesce
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .models import Review, Trek
from .permissions import IsOwnerOrReadOnly, IsStaffOrReadOnly
from .serializers import ReviewSerializer, TrekSerializer


class TrekViewSet(viewsets.ModelViewSet):
    """List, view and manage treks. Staff write; everyone reads."""

    serializer_class = TrekSerializer
    permission_classes = [IsStaffOrReadOnly]
    lookup_field = "slug"
    search_fields = ["name", "region", "description"]
    ordering_fields = ["average_rating", "review_count", "duration_days", "max_altitude_m", "name"]

    def get_queryset(self):
        # Add the average rating and the number of reviews to every trek.
        queryset = Trek.objects.annotate(
            average_rating=Coalesce(Avg("reviews__rating"), 0.0, output_field=FloatField()),
            review_count=Count("reviews"),
        ).order_by("name")

        # Optional filters: /api/v1/treks/?region=Everest&difficulty=hard
        region = self.request.query_params.get("region")
        difficulty = self.request.query_params.get("difficulty")
        if region:
            queryset = queryset.filter(region__iexact=region)
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        return queryset

    @action(detail=False, methods=["get"], pagination_class=None, filter_backends=[])
    def regions(self, request):
        """GET: the distinct regions that have treks (used by the filter dropdown)."""
        names = Trek.objects.order_by("region").values_list("region", flat=True).distinct()
        return Response(list(names))

    @action(detail=True, methods=["get", "post"], permission_classes=[IsAuthenticatedOrReadOnly],
            serializer_class=ReviewSerializer)
    def reviews(self, request, slug=None):
        """GET: reviews for this trek. POST: add my review (one per trek)."""
        trek = self.get_object()

        if request.method == "GET":
            page = self.paginate_queryset(trek.reviews.select_related("user"))
            return self.get_paginated_response(ReviewSerializer(page, many=True).data)

        if Review.objects.filter(trek=trek, user=request.user).exists():
            return Response(
                {"detail": "You have already reviewed this trek."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(trek=trek, user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ReviewViewSet(
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Edit or delete a single review. Only its owner (or staff) may do so."""

    queryset = Review.objects.select_related("user")
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
