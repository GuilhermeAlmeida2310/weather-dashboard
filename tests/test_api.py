"""
Test suite for the Weather Dashboard API.

Run with: pytest -v

External calls to OpenWeather are mocked so the suite runs offline and
never burns real API quota.
"""
import os
import sys
import tempfile
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

os.environ.setdefault("OPENWEATHER_API_KEY", "test-key-for-ci")

# A real temp file, not ":memory:". Each call to get_connection() opens a
# *new* sqlite3 connection, and SQLite's in-memory databases are private per
# connection — data inserted in one call would be invisible to the next,
# making /history always look empty. A temp file behaves like production.
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
os.environ["DATABASE_PATH"] = _tmp_db.name

from app.main import app  # noqa: E402


@pytest.fixture()
def client():
    # `with TestClient(app) as c:` is what actually triggers FastAPI's
    # lifespan (startup/shutdown) events. Instantiating TestClient without
    # the `with` block skips lifespan entirely, so init_db() would never
    # run and every query would fail with "no such table: searches".
    with TestClient(app) as c:
        yield c


FAKE_OPENWEATHER_RESPONSE = {
    "name": "London",
    "main": {"temp": 18.5, "humidity": 60},
    "weather": [{"description": "clear sky"}],
    "wind": {"speed": 3.6},
}


class FakeResponse:
    def __init__(self, status_code, json_data):
        self.status_code = status_code
        self._json_data = json_data

    def json(self):
        return self._json_data


def test_get_weather_success(client):
    with patch("app.api.requests.get", return_value=FakeResponse(200, FAKE_OPENWEATHER_RESPONSE)):
        response = client.get("/weather", params={"city": "London"})
    assert response.status_code == 200
    body = response.json()
    assert body["city"] == "London"
    assert body["temp"] == 18.5
    assert body["weather"] == "clear sky"


def test_get_weather_city_not_found(client):
    with patch("app.api.requests.get", return_value=FakeResponse(404, {})):
        response = client.get("/weather", params={"city": "Nowhereville"})
    assert response.status_code == 404


def test_get_weather_requires_city_param(client):
    response = client.get("/weather")
    assert response.status_code == 422


def test_get_weather_provider_timeout(client):
    import requests

    with patch("app.api.requests.get", side_effect=requests.exceptions.Timeout):
        response = client.get("/weather", params={"city": "London"})
    assert response.status_code == 504


def test_history_returns_list(client):
    with patch("app.api.requests.get", return_value=FakeResponse(200, FAKE_OPENWEATHER_RESPONSE)):
        client.get("/weather", params={"city": "London"})

    response = client.get("/history")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert response.json()[0]["city"] == "London"


def test_rate_limit_blocks_after_threshold(client):
    with patch("app.api.requests.get", return_value=FakeResponse(200, FAKE_OPENWEATHER_RESPONSE)):
        responses = [client.get("/weather", params={"city": "London"}) for _ in range(11)]
    assert responses[-1].status_code == 429
