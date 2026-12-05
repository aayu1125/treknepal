from django.urls import path

from . import views

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("treks/", views.TrekListView.as_view(), name="trek-list"),
    path("treks/<slug:slug>/", views.trek_detail, name="trek-detail"),
    path("blog/", views.BlogListView.as_view(), name="blog-list"),
    path("blog/<slug:slug>/", views.post_detail, name="post-detail"),
    path("login/", views.LoginView.as_view(), name="login"),
]
