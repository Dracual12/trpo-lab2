"""HTTP-тесты API пользователей, полученные за 15 итераций TDD."""

import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from wsgiref.simple_server import WSGIRequestHandler, make_server

from users_api import create_app


class QuietHandler(WSGIRequestHandler):
    def log_message(self, format, *args):
        pass


class UserAPITests(unittest.TestCase):
    def setUp(self):
        self.server = make_server(
            "127.0.0.1", 0, create_app(), handler_class=QuietHandler
        )
        self.thread = threading.Thread(
            target=self.server.serve_forever,
            kwargs={"poll_interval": 0.01},
            daemon=True,
        )
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.thread.join(timeout=2)
        self.server.server_close()

    def request(self, method, path, payload=None, raw=None):
        data = (
            raw
            if raw is not None
            else (json.dumps(payload).encode() if payload is not None else None)
        )
        request = Request(
            self.url + path,
            data=data,
            method=method,
            headers={"Content-Type": "application/json"},
        )
        try:
            response = urlopen(request, timeout=3)
        except HTTPError as error:
            response = error
        with response:
            body = response.read().decode()
            try:
                body = json.loads(body) if body else None
            except json.JSONDecodeError:
                pass
            return response.status, body, response.headers

    def create_user(self, name="Anna", email="anna@example.test"):
        status, user, _ = self.request("POST", "/users", {"name": name, "email": email})
        self.assertEqual(status, 201)
        return user

    def test_01_empty_list(self):
        status, body, headers = self.request("GET", "/users")
        self.assertEqual(status, 200)
        self.assertEqual(body, [])
        self.assertIn("application/json", headers["Content-Type"])

    def test_02_create_user(self):
        status, user, headers = self.request(
            "POST", "/users", {"name": "Anna", "email": "anna@example.test"}
        )
        self.assertEqual(status, 201)
        self.assertEqual(user, {"id": 1, "name": "Anna", "email": "anna@example.test"})
        self.assertEqual(headers["Location"], "/users/1")
        second = self.create_user("Boris", "boris@example.test")
        self.assertEqual(second["id"], 2)
        self.assertEqual(len(self.request("GET", "/users")[1]), 2)

    def test_03_get_user(self):
        user = self.create_user()
        status, body, _ = self.request("GET", f"/users/{user['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(body, user)

    def test_04_get_missing(self):
        status, body, _ = self.request("GET", "/users/999")
        self.assertEqual(status, 404)
        self.assertIn("error", body)

    def test_05_validate_name(self):
        for payload in [
            {"name": " ", "email": "a@example.test"},
            {"email": "a@example.test"},
            {"name": 42, "email": "a@example.test"},
        ]:
            with self.subTest(payload=payload):
                self.assertEqual(self.request("POST", "/users", payload)[0], 400)
        self.assertEqual(self.create_user(" Anna ")["name"], "Anna")

    def test_06_validate_email(self):
        for email in ["wrong", "a@", "a@b", None, "a b@example.test"]:
            with self.subTest(email=email):
                self.assertEqual(
                    self.request("POST", "/users", {"name": "Anna", "email": email})[0],
                    400,
                )
        self.assertEqual(
            self.create_user(email=" ANNA@Example.Test ")["email"], "anna@example.test"
        )

    def test_07_duplicate_email(self):
        self.create_user()
        status, body, _ = self.request(
            "POST", "/users", {"name": "Other", "email": "ANNA@example.test"}
        )
        self.assertEqual(status, 409)
        self.assertIn("error", body)
        self.assertEqual(len(self.request("GET", "/users")[1]), 1)

    def test_08_patch_user(self):
        user = self.create_user()
        status, body, _ = self.request(
            "PATCH", "/users/1", {"name": "Boris", "email": "boris@example.test"}
        )
        self.assertEqual(status, 200)
        self.assertEqual(body["id"], user["id"])
        self.assertEqual(body["name"], "Boris")
        self.assertEqual(
            self.request("GET", "/users/1")[1]["email"], "boris@example.test"
        )

    def test_09_patch_missing(self):
        status, body, _ = self.request("PATCH", "/users/999", {"name": "Anna"})
        self.assertEqual(status, 404)
        self.assertIn("error", body)

    def test_10_patch_validation_atomic(self):
        original = self.create_user()
        self.create_user("Boris", "boris@example.test")
        for payload, expected in [
            ({"name": ""}, 400),
            ({"email": "wrong"}, 400),
            ({"id": 99}, 400),
            ({}, 400),
            ({"email": "BORIS@example.test"}, 409),
        ]:
            with self.subTest(payload=payload):
                self.assertEqual(
                    self.request("PATCH", "/users/1", payload)[0], expected
                )
                self.assertEqual(self.request("GET", "/users/1")[1], original)

    def test_11_delete_user(self):
        self.create_user()
        self.create_user("Boris", "boris@example.test")
        status, body, _ = self.request("DELETE", "/users/1")
        self.assertEqual(status, 204)
        self.assertIsNone(body)
        self.assertEqual(self.request("GET", "/users/1")[0], 404)
        self.assertEqual(self.request("GET", "/users/2")[0], 200)

    def test_12_delete_missing(self):
        self.create_user()
        self.assertEqual(self.request("DELETE", "/users/1")[0], 204)
        self.assertEqual(self.request("DELETE", "/users/1")[0], 404)
        self.assertEqual(self.request("DELETE", "/users/999")[0], 404)

    def test_13_invalid_json(self):
        self.create_user()
        for method, path in [("POST", "/users"), ("PATCH", "/users/1")]:
            with self.subTest(method=method):
                status, body, _ = self.request(method, path, raw=b"{")
                self.assertEqual(status, 400)
                self.assertIn("error", body)
        self.assertEqual(self.request("GET", "/users/1")[1]["name"], "Anna")

    def test_14_invalid_id(self):
        for identifier in ["abc", "0", "-1", "1.5"]:
            for method in ["GET", "PATCH", "DELETE"]:
                with self.subTest(identifier=identifier, method=method):
                    self.assertEqual(
                        self.request(method, "/users/" + identifier, {"name": "Anna"})[
                            0
                        ],
                        400,
                    )

    def test_15_method_not_allowed(self):
        self.create_user()
        for method, path, allowed in [
            ("PUT", "/users", "GET, POST"),
            ("POST", "/users/1", "GET, PATCH, DELETE"),
        ]:
            with self.subTest(method=method, path=path):
                status, body, headers = self.request(method, path, {})
                self.assertEqual(status, 405)
                self.assertEqual(headers["Allow"], allowed)
        self.assertEqual(self.request("GET", "/unknown")[0], 404)


if __name__ == "__main__":
    unittest.main()
