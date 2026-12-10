"""Учебный HTTP API пользователей. Данные хранятся в памяти процесса."""

import json
from http import HTTPStatus
from wsgiref.simple_server import make_server
import re


class APIError(Exception):
    """Ошибка запроса с HTTP-статусом и понятным сообщением."""

    def __init__(self, status, message):
        self.status = status
        self.message = message


class UsersAPI:
    """Обрабатывает запросы к коллекции пользователей и отдельной записи."""

    def __init__(self):
        self.users = {}
        self.next_id = 1

    def __call__(self, environ, start_response):
        try:
            status, data, headers = self._dispatch(environ)
        except APIError as error:
            status, data, headers = error.status, {"error": error.message}, []
        except (json.JSONDecodeError, UnicodeDecodeError):
            status, data, headers = 400, {"error": "Некорректный JSON"}, []
        return self._respond(start_response, status, data, headers)

    @staticmethod
    def _respond(start_response, status, data, headers):
        body = (
            b""
            if data is None
            else json.dumps(data, ensure_ascii=False).encode("utf-8")
        )
        start_response(
            f"{status} {HTTPStatus(status).phrase}",
            [
                ("Content-Type", "application/json; charset=utf-8"),
                ("Content-Length", str(len(body))),
            ]
            + headers,
        )
        return [body]

    def _dispatch(self, environ):
        method = environ["REQUEST_METHOD"]
        path = environ["PATH_INFO"]
        if path == "/users" or path.startswith("/users/"):
            allowed = (
                ("GET", "POST") if path == "/users" else ("GET", "PATCH", "DELETE")
            )
            if method not in allowed:
                return (
                    405,
                    {"error": "Метод не поддерживается"},
                    [("Allow", ", ".join(allowed))],
                )
        if path == "/users":
            if method == "GET":
                return 200, list(self.users.values()), []
            if method == "POST":
                payload = self._read_payload(environ)
                payload = self._validate(payload)
                if any(
                    user["email"] == payload["email"] for user in self.users.values()
                ):
                    raise APIError(409, "Email уже используется")
                user = {
                    "id": self.next_id,
                    "name": payload["name"],
                    "email": payload["email"],
                }
                self.users[self.next_id] = user
                self.next_id += 1
                return 201, user, [("Location", f"/users/{user['id']}")]
        if path.startswith("/users/"):
            identifier = path[len("/users/") :]
            if not re.fullmatch(r"[1-9][0-9]*", identifier):
                raise APIError(400, "ID должен быть положительным целым числом")
            user_id = int(identifier)
            if method == "GET":
                return 200, self._find(user_id), []
            if method == "PATCH":
                user = self._find(user_id)
                payload = self._read_payload(environ)
                if (
                    not isinstance(payload, dict)
                    or not payload
                    or set(payload) - {"name", "email"}
                ):
                    raise APIError(400, "Разрешены только name и email")
                updated = self._validate(
                    {
                        "name": payload.get("name", user["name"]),
                        "email": payload.get("email", user["email"]),
                    }
                )
                if any(
                    other["id"] != user_id and other["email"] == updated["email"]
                    for other in self.users.values()
                ):
                    raise APIError(409, "Email уже используется")
                self.users[user_id] = {"id": user_id, **updated}
                return 200, self.users[user_id], []
            if method == "DELETE":
                self._find(user_id)
                del self.users[user_id]
                return 204, None, []
        return 404, {"error": "Маршрут не найден"}, []

    @staticmethod
    def _read_payload(environ):
        length = int(environ.get("CONTENT_LENGTH") or 0)
        return json.loads(environ["wsgi.input"].read(length).decode("utf-8"))

    @staticmethod
    def _validate(payload):
        if not isinstance(payload, dict) or set(payload) != {"name", "email"}:
            raise APIError(400, "Нужны поля name и email")
        if not isinstance(payload["name"], str) or not payload["name"].strip():
            raise APIError(400, "Имя должно быть непустой строкой")
        payload = {**payload, "name": payload["name"].strip()}
        if not isinstance(payload["email"], str) or not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", payload["email"].strip()
        ):
            raise APIError(400, "Некорректный email")
        payload["email"] = payload["email"].strip().lower()
        return payload

    def _find(self, user_id):
        if user_id not in self.users:
            raise APIError(404, "Пользователь не найден")
        return self.users[user_id]


def create_app():
    """Создает независимый экземпляр приложения с пустым хранилищем."""
    return UsersAPI()


if __name__ == "__main__":
    with make_server("127.0.0.1", 8084, create_app()) as server:
        print("Users API: http://127.0.0.1:8084", flush=True)
        server.serve_forever()
