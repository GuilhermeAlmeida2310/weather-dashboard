from pydantic import BaseModel, Field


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


class ErrorResponse(BaseModel):
    detail: str = Field(..., description="Human-readable error message")
