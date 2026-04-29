from fastapi import APIRouter, Query, HTTPException
from .models import WeatherResponse, SearchHistory
from .database import get_connection
import requests
import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

router = APIRouter()

@router.get("/weather", response_model=WeatherResponse)
def get_weather(city: str = Query(..., description="City name")):
    if not OPENWEATHER_API_KEY:
        raise HTTPException(status_code=500, detail="API key not configured.")

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric"
    response = requests.get(url)
    if response.status_code != 200:
        raise HTTPException(status_code=404, detail="City not found.")

    data = response.json()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO searches (city, temp, weather) VALUES (?, ?, ?)",
        (data['name'], data['main']['temp'], data['weather'][0]['description'])
    )
    conn.commit()
    conn.close()

    return WeatherResponse(
        city=data["name"],
        temp=data["main"]["temp"],
        weather=data["weather"][0]["description"],
        humidity=data["main"]["humidity"],
        wind=data["wind"]["speed"]
    )

@router.get("/history", response_model=list[SearchHistory])
def get_history():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM searches ORDER BY timestamp DESC LIMIT 10")
    rows = cur.fetchall()
    conn.close()
    return [SearchHistory(**dict(row)) for row in rows]