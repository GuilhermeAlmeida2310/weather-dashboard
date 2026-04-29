from pydantic import BaseModel

class WeatherResponse(BaseModel):
    city: str
    temp: float
    weather: str
    humidity: int
    wind: float

class SearchHistory(BaseModel):
    id: int
    city: str
    temp: float
    weather: str
    timestamp: str