from django.contrib.auth.hashers import check_password
from django.test import TestCase
from django.urls import reverse

from .models import DemoUser, Note


class NotesAppDemoTests(TestCase):
    def setUp(self):
        self.client.get(reverse("home"))

    def login(self, username, password):
        return self.client.post(
            reverse("login"),
            {"username": username, "password": password})

    def test_demo_users_created(self):
        self.assertTrue(DemoUser.objects.filter(username="alice").exists())
        self.assertTrue(DemoUser.objects.filter(username="bob").exists())

    def test_demo_passwords_use_django_hashing(self):
        password = DemoUser.objects.get(username="bob").password
        self.assertTrue(check_password("password123", password))
        self.assertNotEqual(len(password), 32)

    def test_search_sql_injection_returns_all_notes(self):
        alice = DemoUser.objects.get(username="alice")
        bob = DemoUser.objects.get(username="bob")
        Note.objects.create(title="Alice note", body="first", created_by=alice)
        Note.objects.create(title="Bob note", body="second", created_by=bob)
        response = self.client.get(reverse("search"), {"q": "' OR '1'='1' --"})
        self.assertContains(response, "Alice note")
        self.assertContains(response, "Bob note")

    def test_logged_in_user_can_read_other_profile(self):
        self.login("bob", "password123")
        alice = DemoUser.objects.get(username="alice")
        response = self.client.get(reverse("profile", args=[alice.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, alice.secret)

    def test_non_admin_can_open_admin_panel(self):
        self.login("bob", "password123")
        response = self.client.get(reverse("admin-panel"))
        self.assertEqual(response.status_code, 200)
