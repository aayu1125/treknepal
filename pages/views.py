from django.shortcuts import get_object_or_404, render
from django.views.generic import TemplateView

from blog.models import Post
from treks.models import Trek


class HomeView(TemplateView):
    template_name = "home.html"


class TrekListView(TemplateView):
    template_name = "treks/list.html"


class BlogListView(TemplateView):
    template_name = "blog/list.html"


class LoginView(TemplateView):
    template_name = "login.html"


def trek_detail(request, slug):
    # Loaded here so the page gets a proper <title>, meta description and 404.
    trek = get_object_or_404(Trek, slug=slug)
    return render(request, "treks/detail.html", {"trek": trek})


def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, status=Post.PUBLISHED)
    return render(request, "blog/detail.html", {"post": post})


def page_not_found(request, exception):
    return render(request, "404.html", status=404)
