"""
Weather data models
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class WeatherData:
    """Weather data model"""
    city: str
    country: str
    temperature: float
    feels_like: float
    humidity: int
    pressure: float
    description: str
    wind_speed: float
    visibility: float
    api_source: str

    def to_dict(self) -> dict:
        """Convert to dictionary representation"""
        return {
            'city': self.city,
            'country': self.country,
            'temperature': self.temperature,
            'feels_like': self.feels_like,
            'humidity': self.humidity,
            'pressure': self.pressure,
            'description': self.description,
            'wind_speed': self.wind_speed,
            'visibility': self.visibility,
            'api_source': self.api_source
        }

    def __str__(self) -> str:
        """String representation of weather data"""
        return (
            f"Weather in {self.city}, {self.country}:\n"
            f"Temperature: {self.temperature}°C (feels like {self.feels_like}°C)\n"
            f"Description: {self.description}\n"
            f"Humidity: {self.humidity}%\n"
            f"Pressure: {self.pressure} hPa\n"
            f"Wind Speed: {self.wind_speed:.1f} m/s\n"
            f"Visibility: {self.visibility} km\n"
            f"Data source: {self.api_source}")


@dataclass
class LocationData:
    """Location data model"""
    city: str
    state: Optional[str]
    country: str
    postal_code: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    def to_dict(self) -> dict:
        """Convert to dictionary representation"""
        return {
            'city': self.city,
            'state': self.state,
            'country': self.country,
            'postal_code': self.postal_code,
            'latitude': self.latitude,
            'longitude': self.longitude
        }
