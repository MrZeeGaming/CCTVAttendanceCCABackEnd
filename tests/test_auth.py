import unittest

from app import create_app


class AuthTestCase(unittest.TestCase):
    def setUp(self):
        app = create_app({"TESTING": True, "SECRET_KEY": "test-secret"})
        self.client = app.test_client()

    def test_student_login_returns_student_redirect(self):
        response = self.client.post(
            "/api/login",
            json={"email": "student@example.com", "password": "student123"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["redirect_url"], "/student")
        self.assertEqual(response.get_json()["user"]["role"], "student")

    def test_teacher_login_returns_teacher_redirect(self):
        response = self.client.post(
            "/api/login",
            json={"email": "teacher@example.com", "password": "teacher123"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["redirect_url"], "/teacher")
        self.assertEqual(response.get_json()["user"]["role"], "teacher")

    def test_admin_login_returns_admin_redirect(self):
        response = self.client.post(
            "/api/login",
            json={"email": "admin@example.com", "password": "admin123"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["redirect_url"], "/admin")
        self.assertEqual(response.get_json()["user"]["role"], "admin")

    def test_invalid_login_is_rejected(self):
        response = self.client.post(
            "/api/login",
            json={"email": "admin@example.com", "password": "wrong"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.get_json()["error"], "Invalid email or password")

    def test_user_cannot_open_another_role_page(self):
        self.client.post(
            "/api/login",
            json={"email": "student@example.com", "password": "student123"},
        )

        response = self.client.get("/admin", headers={"Accept": "application/json"})

        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.get_json()["error"], "Forbidden")


if __name__ == "__main__":
    unittest.main()
