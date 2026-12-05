from django.contrib.auth import get_user_model
from django.core.cache import cache
from rest_framework.test import APITestCase

from .models import Category, Comment, Post

User = get_user_model()


class BlogAPITests(APITestCase):
    def setUp(self):
        cache.clear()
        self.staff = User.objects.create_user("staff", password="pass12345", is_staff=True)
        self.user = User.objects.create_user("hiker", password="pass12345")
        self.plan = Category.objects.create(name="Trek Planning")
        self.story = Category.objects.create(name="Trail Stories")
        self.live = Post.objects.create(
            title="Packing List", body="Boots.", category=self.plan, author=self.staff, status="published"
        )
        self.draft = Post.objects.create(
            title="Secret Draft", body="Not ready.", category=self.story, author=self.staff
        )

    def test_slug_and_published_date_are_automatic(self):
        self.assertEqual(self.live.slug, "packing-list")
        self.assertIsNotNone(self.live.published_at)
        self.assertIsNone(self.draft.published_at)

    def test_public_sees_only_published_posts(self):
        slugs = [p["slug"] for p in self.client.get("/api/v1/posts/").data["results"]]
        self.assertEqual(slugs, ["packing-list"])
        self.assertEqual(self.client.get("/api/v1/posts/secret-draft/").status_code, 404)

    def test_staff_can_see_drafts(self):
        self.client.force_authenticate(self.staff)
        self.assertEqual(self.client.get("/api/v1/posts/").data["count"], 2)

    def test_filter_by_category_and_search(self):
        self.client.force_authenticate(self.staff)
        response = self.client.get("/api/v1/posts/?category=trail-stories")
        self.assertEqual([p["slug"] for p in response.data["results"]], ["secret-draft"])
        self.assertEqual(self.client.get("/api/v1/posts/?search=boots").data["count"], 1)

    def test_only_staff_can_create_posts(self):
        payload = {"title": "New", "body": "Text", "category": "trek-planning", "status": "published"}
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.post("/api/v1/posts/", payload).status_code, 403)
        self.client.force_authenticate(self.staff)
        response = self.client.post("/api/v1/posts/", payload)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["author"], "staff")

    def test_comments_need_login_and_approval(self):
        url = "/api/v1/posts/packing-list/comments/"
        self.assertEqual(self.client.post(url, {"body": "Nice"}).status_code, 401)

        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.post(url, {"body": "Nice"}).status_code, 201)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(url).data["count"], 0)  # not approved yet

        Comment.objects.update(is_approved=True)
        self.assertEqual(self.client.get(url).data["count"], 1)
        self.assertEqual(self.client.get("/api/v1/posts/packing-list/").data["comment_count"], 1)

    def test_only_owner_can_delete_comment(self):
        comment = Comment.objects.create(post=self.live, user=self.user, body="Hi", is_approved=True)
        other = User.objects.create_user("other", password="pass12345")
        self.client.force_authenticate(other)
        self.assertEqual(self.client.delete(f"/api/v1/comments/{comment.id}/").status_code, 403)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.delete(f"/api/v1/comments/{comment.id}/").status_code, 204)

    def test_categories_endpoint(self):
        self.assertEqual(len(self.client.get("/api/v1/categories/").data), 2)

    def test_swagger_docs_load(self):
        self.assertEqual(self.client.get("/swagger/?format=openapi").status_code, 200)
        self.assertEqual(self.client.get("/swagger/").status_code, 200)
