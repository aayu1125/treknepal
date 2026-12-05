from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from blog.views import CategoryViewSet, CommentViewSet, PostViewSet
from treks.views import ReviewViewSet, TrekViewSet

router = DefaultRouter()
router.register("treks", TrekViewSet, basename="trek")
router.register("reviews", ReviewViewSet, basename="review")
router.register("posts", PostViewSet, basename="post")
router.register("categories", CategoryViewSet, basename="category")
router.register("comments", CommentViewSet, basename="comment")

# Swagger / ReDoc documentation
schema_view = get_schema_view(
    openapi.Info(
        title="TrekNepal API",
        default_version="v1",
        description="Trek guide and travel blog API. Reading is public; writing needs a JWT.",
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api-auth/", include("rest_framework.urls")),  # login for Swagger and the browsable API
    path("ckeditor5/", include("django_ckeditor_5.urls")),
    path("swagger/", schema_view.with_ui("swagger", cache_timeout=0), name="swagger"),
    path("redoc/", schema_view.with_ui("redoc", cache_timeout=0), name="redoc"),
    path("api/v1/auth/token/", TokenObtainPairView.as_view(), name="token_obtain"),
    path("api/v1/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/v1/", include(router.urls)),
    path("", include("pages.urls")),
]

# Serve uploaded files locally. In production they live on Cloudinary.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "pages.views.page_not_found"
