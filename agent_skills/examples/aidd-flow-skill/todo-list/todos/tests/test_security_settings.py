from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from todo_project.settings import load_security_settings


class SecuritySettingsTests(SimpleTestCase):
    def test_defaults_to_debug_false_and_ephemeral_secret_for_local_only(self):
        secret_key, debug, allowed_hosts = load_security_settings({})

        self.assertFalse(debug)
        self.assertEqual(allowed_hosts, ["localhost", "127.0.0.1", "testserver"])
        self.assertGreaterEqual(len(secret_key), 32)
        self.assertNotEqual(secret_key, "development-only-secret-key")

        second_secret_key, _, _ = load_security_settings({})
        self.assertNotEqual(secret_key, second_secret_key)

    def test_allows_debug_true_for_local_only(self):
        _, debug, _ = load_security_settings({"DJANGO_DEBUG": "true"})

        self.assertTrue(debug)

    def test_rejects_missing_secret_key_for_non_local_hosts(self):
        with self.assertRaises(ImproperlyConfigured):
            load_security_settings({"DJANGO_ALLOWED_HOSTS": "192.168.1.10"})

    def test_rejects_known_placeholder_secret_key(self):
        with self.assertRaises(ImproperlyConfigured):
            load_security_settings({"DJANGO_SECRET_KEY": "development-only-secret-key"})

    def test_rejects_short_secret_key_for_non_local_hosts(self):
        with self.assertRaises(ImproperlyConfigured):
            load_security_settings(
                {
                    "DJANGO_ALLOWED_HOSTS": "192.168.1.10",
                    "DJANGO_SECRET_KEY": "too-short-secret",
                }
            )

    def test_rejects_django_insecure_prefix_for_non_local_hosts(self):
        with self.assertRaises(ImproperlyConfigured):
            load_security_settings(
                {
                    "DJANGO_ALLOWED_HOSTS": "192.168.1.10",
                    "DJANGO_SECRET_KEY": "django-insecure-" + "a" * 40,
                }
            )

    def test_rejects_debug_true_for_non_local_hosts(self):
        with self.assertRaises(ImproperlyConfigured):
            load_security_settings(
                {
                    "DJANGO_ALLOWED_HOSTS": "192.168.1.10",
                    "DJANGO_SECRET_KEY": "a" * 48,
                    "DJANGO_DEBUG": "true",
                }
            )

    def test_accepts_strong_secret_key_for_non_local_hosts(self):
        secret = "s" * 48
        secret_key, debug, allowed_hosts = load_security_settings(
            {
                "DJANGO_ALLOWED_HOSTS": "192.168.1.10, todo-pc.local",
                "DJANGO_SECRET_KEY": secret,
            }
        )

        self.assertEqual(secret_key, secret)
        self.assertFalse(debug)
        self.assertIn("192.168.1.10", allowed_hosts)
        self.assertIn("todo-pc.local", allowed_hosts)

    def test_admin_route_is_disabled(self):
        response = self.client.get("/admin/")

        self.assertEqual(response.status_code, 404)
