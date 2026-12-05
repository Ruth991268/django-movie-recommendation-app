from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from reviews.models import Movie, Review


@override_settings(OMDB_API_KEY="")
class CinemaTests(TestCase):
    def test_home_and_genre(self):
        self.assertContains(self.client.get("/"), "Arrival")
        response = self.client.get("/", {"genre": "Animation"})
        self.assertContains(response, "Spirited Away")
        self.assertNotContains(response, "Interstellar")

    def test_search_without_key(self):
        response = self.client.get("/", {"q": "interstellar"})
        self.assertContains(response, "Interstellar")
        self.assertContains(response, "Live search is unavailable")

    def test_live_search(self):
        with patch("movies.views.fetch_from_omdb", return_value={"Search": [
            {"imdbID": "tt0133093", "Title": "The Matrix"}]}):
            self.assertContains(self.client.get("/", {"q": "Matrix"}), "The Matrix")

    def test_unavailable_movie(self):
        response = self.client.get(reverse("movies-detail-html", args=["tt0000000"]))
        self.assertContains(response, "Film unavailable", status_code=404)

    def test_save_and_review(self):
        self.client.force_login(User.objects.create_user("viewer"))
        response = self.client.post(reverse("toggle-favorite"), {
            "movie_id": "tt2543164", "movie_title": "Arrival"}, follow=True)
        self.assertContains(response, "Because you saved Arrival")
        self.assertContains(response, "Interstellar")
        detail = reverse("movies-detail-html", args=["tt2543164"])
        response = self.client.post(detail, {"rating": 9, "content": "Worth a second viewing."}, follow=True)
        self.assertContains(response, "Worth a second viewing.")
        self.assertContains(self.client.get("/", {"top_rated": "1"}), "9.0/10")

    def test_owner_can_edit_review(self):
        owner = User.objects.create_user("writer")
        movie = Movie.objects.create(imdb_id="tt2543164", title="Arrival")
        review = Review.objects.create(user=owner, movie=movie, content="Wonderful", rating=9)
        self.client.force_login(owner)
        response = self.client.patch(reverse("review-detail", args=[review.pk]),
                                     {"rating": 8}, content_type="application/json")
        self.assertEqual(response.status_code, 200)

    def test_permission_requires_review_owner(self):
        from reviews.views import ReviewOwnerOrReadOnly
        from types import SimpleNamespace
        request = SimpleNamespace(method="PATCH", user=SimpleNamespace(id=2))
        self.assertFalse(ReviewOwnerOrReadOnly().has_object_permission(
            request, None, SimpleNamespace(user_id=1)))

    def test_watchable_films(self):
        from .catalog import FULL_FILMS
        home = self.client.get("/")
        for film_id, video in FULL_FILMS.items():
            url = reverse("movies-detail-html", args=[film_id])
            self.assertContains(home, url + "#watch")
            self.assertContains(self.client.get(url), "youtube-nocookie.com/embed/" + video)
        discovery_only = self.client.get(reverse("movies-detail-html", args=["tt2543164"]))
        self.assertNotContains(discovery_only, "youtube-nocookie.com/embed/")
