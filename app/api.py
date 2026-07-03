import requests
from fastapi import APIRouter, HTTPException, Query, Request
from slowapi import Limiter
from slowapi.util import get_remote_address

from .config import settings
from .database import get_connection
from .models import ErrorResponse, SearchHistory, WeatherResponse
from .utils import format_timestamp

limiter = Limiter(key_func=get_remote_address)
router = APIRouter()

_ERROR_RESPONSES = {
    404: {"model": ErrorResponse, "description": "City not found"},
    429: {"model": ErrorResponse, "description": "Rate limit exceeded"},
    500: {"model": ErrorResponse, "description": "Server or provider configuration error"},
    502: {"model": ErrorResponse, "description": "Weather provider unavailable or returned bad data"},
    504: {"model": ErrorResponse, "description": "Weather provider timed out"},
}


@router.get("/weather", response_model=WeatherResponse, responses=_ERROR_RESPONSES)
@limiter.limit("10/minute")
def get_weather(request: Request, city: str = Query(..., min_length=1, max_length=100)):
    """Fetches current weather for a city and logs the search to history."""
    params = {"q": city, "appid": settings.OPENWEATHER_API_KEY, "units": "metric"}

    try:
        response = requests.get(
            settings.OPENWEATHER_BASE_URL,
            params=params,
            timeout=settings.REQUEST_TIMEOUT_SECONDS,
        )
    except requests.exceptions.Timeout:
        raise HTTPException(status_code=504, detail="Weather provider timed out. Try again.")
    except requests.exceptions.RequestException:
        raise HTTPException(status_code=502, detail="Could not reach the weather provider.")

    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="City not found.")
    if response.status_code == 401:
        # Never leak provider error details (could hint at key issues) to the client.
        raise HTTPException(status_code=500, detail="Weather provider rejected the request.")
    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Unexpected error from weather provider.")

    data = response.json()

    try:
        city_name = data["name"]
        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        weather_desc = data["weather"][0]["description"]
        wind_speed = data["wind"]["speed"]
    except (KeyError, IndexError, TypeError):
        # A 200 status with an unexpected body shape is rare, but should
        # never surface as a raw, unhandled 500 with a stack trace.
        raise HTTPException(status_code=502, detail="Unexpected response format from weather provider.")

    with get_connection() as conn:
        conn.execute(
            "INSERT INTO searches (city, temp, weather) VALUES (?, ?, ?)",
            (city_name, temp, weather_desc),
        )
        conn.commit()

    return WeatherResponse(
        city=city_name,
        temp=temp,
        weather=weather_desc,
        humidity=humidity,
        wind=wind_speed,
    )


@router.get("/history", response_model=list[SearchHistory])
def get_history():
    """Returns the 10 most recent searches, with human-friendly timestamps."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM searches ORDER BY timestamp DESC LIMIT 10"
        ).fetchall()

    history = []
    for row in rows:
        entry = dict(row)
        entry["timestamp"] = format_timestamp(entry["timestamp"])
        history.append(SearchHistory(**entry))
    return history
