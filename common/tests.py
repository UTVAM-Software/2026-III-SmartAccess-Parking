"""Tests for public endpoint abuse protection."""

from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse


class PublicRateLimitTests(TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_login_limits_repeated_failed_passwords(self):
        url = reverse("login")
        payload = {"username": "unknown-user", "password": "incorrect"}

        for _ in range(9):
            response = self.client.post(url, payload)
            self.assertEqual(response.status_code, 200)
            if _ == 0:
                self.assertContains(response, "smartaccess-parking-logo.jpeg")

        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response["Retry-After"], "900")
        self.assertContains(response, "Espera un momento", status_code=429)

    def test_public_registration_limits_repeated_submissions(self):
        url = reverse("usuarios:registro_publico")

        for _ in range(5):
            response = self.client.post(url, {})
            self.assertEqual(response.status_code, 200)
            if _ == 0:
                self.assertContains(response, "smartaccess-parking-logo.jpeg")

        response = self.client.post(url, {})
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response["Retry-After"], "3600")
