from django.contrib.auth import get_user_model
from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Review, Trek

User = get_user_model()


class TrekAPITests(APITestCase):
    def setUp(self):
        cache.clear()  # reset throttle counters between tests
        self.staff = User.objects.create_user("staff", password="pass12345", is_staff=True)
        self.user = User.objects.create_user("hiker", password="pass12345")
        self.other = User.objects.create_user("other", password="pass12345")
        self.trek = Trek.objects.create(
            name="Poon Hill Trek", region="Annapurna", difficulty="easy",
            duration_days=4, max_altitude_m=3210, best_season="Mar-May", description="Short trek.",
        )
        self.ebc = Trek.objects.create(
            name="Everest Base Camp", region="Everest", difficulty="hard",
            duration_days=14, max_altitude_m=5364, best_season="Mar-May", description="Big trek.",
        )

    def test_anyone_can_list_treks_and_slug_is_generated(self):
        response = self.client.get("/api/v1/treks/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(self.trek.slug, "poon-hill-trek")

    def test_filter_by_region_and_difficulty(self):
        response = self.client.get("/api/v1/treks/?region=annapurna")
        self.assertEqual([t["slug"] for t in response.data["results"]], ["poon-hill-trek"])
        response = self.client.get("/api/v1/treks/?difficulty=hard")
        self.assertEqual([t["slug"] for t in response.data["results"]], ["everest-base-camp"])

    def test_search_and_ordering(self):
        response = self.client.get("/api/v1/treks/?search=everest")
        self.assertEqual(response.data["count"], 1)
        response = self.client.get("/api/v1/treks/?ordering=-max_altitude_m")
        self.assertEqual(response.data["results"][0]["slug"], "everest-base-camp")

    def test_only_staff_can_create_trek(self):
        payload = {
            "name": "Langtang", "region": "Langtang", "difficulty": "moderate",
            "duration_days": 7, "max_altitude_m": 3870, "best_season": "Oct", "description": "Valley.",
        }
        self.assertEqual(self.client.post("/api/v1/treks/", payload).status_code, 401)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.post("/api/v1/treks/", payload).status_code, 403)
        self.client.force_authenticate(self.staff)
        self.assertEqual(self.client.post("/api/v1/treks/", payload).status_code, 201)

    def test_average_rating_and_review_count(self):
        Review.objects.create(trek=self.trek, user=self.user, rating=5)
        Review.objects.create(trek=self.trek, user=self.other, rating=4)
        data = self.client.get("/api/v1/treks/poon-hill-trek/").data
        self.assertEqual(data["average_rating"], 4.5)
        self.assertEqual(data["review_count"], 2)

    def test_one_review_per_user_per_trek(self):
        self.client.force_authenticate(self.user)
        url = "/api/v1/treks/poon-hill-trek/reviews/"
        self.assertEqual(self.client.post(url, {"rating": 5, "comment": "Great"}).status_code, 201)
        self.assertEqual(self.client.post(url, {"rating": 3}).status_code, 400)

    def test_review_requires_login_and_valid_rating(self):
        url = "/api/v1/treks/poon-hill-trek/reviews/"
        self.assertEqual(self.client.post(url, {"rating": 5}).status_code, 401)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.post(url, {"rating": 9}).status_code, 400)

    def test_only_owner_can_edit_review(self):
        review = Review.objects.create(trek=self.trek, user=self.user, rating=4)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.patch(f"/api/v1/reviews/{review.id}/", {"rating": 1}).status_code, 403)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.patch(f"/api/v1/reviews/{review.id}/", {"rating": 3}).status_code, 200)

    def test_jwt_login(self):
        response = self.client.post(
            "/api/v1/auth/token/", {"username": "hiker", "password": "pass12345"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        bad = self.client.post("/api/v1/auth/token/", {"username": "hiker", "password": "nope"})
        self.assertEqual(bad.status_code, 401)

    def test_trek_can_store_a_map_point(self):
        self.trek.latitude, self.trek.longitude = 28.4, 83.68
        self.trek.save()
        data = self.client.get("/api/v1/treks/poon-hill-trek/").data
        self.assertEqual((data["latitude"], data["longitude"]), (28.4, 83.68))

    def test_trek_can_have_a_video(self):
        self.trek.video_url = "https://www.youtube.com/watch?v=fgFov7Ykurg"
        self.trek.save()
        data = self.client.get("/api/v1/treks/poon-hill-trek/").data
        self.assertIn("fgFov7Ykurg", data["video_url"])
        self.assertEqual(self.client.get("/api/v1/treks/everest-base-camp/").data["video_url"], "")

    def test_regions_endpoint(self):
        response = self.client.get("/api/v1/treks/regions/")
        self.assertEqual(response.data, ["Annapurna", "Everest"])
