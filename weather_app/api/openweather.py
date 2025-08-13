"""
OpenWeatherMap API client for fetching weather data
"""
import requests
import os
from typing import Dict, Optional
from ..models.weather import WeatherData


class OpenWeatherMapAPI:
    """Client for OpenWeatherMap API"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('OPENWEATHER_API_KEY')
        self.base_url = "https://api.openweathermap.org/data/2.5"

        if not self.api_key:
            raise ValueError("OpenWeatherMap API key is required")

    def get_weather_by_city(self,
                            city: str,
                            country_code: str = "") -> WeatherData:
        """
        Get weather data by city name
        
        Args:
            city: City name
            country_code: Optional country code (e.g., 'IN' for India)
            
        Returns:
            WeatherData object
            
        Raises:
            requests.RequestException: If API request fails
            ValueError: If city not found
        """
        query = f"{city},{country_code}" if country_code else city
        url = f"{self.base_url}/weather"

        params = {'q': query, 'appid': self.api_key, 'units': 'metric'}

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if response.status_code == 404:
                raise ValueError(f"City '{city}' not found")

            return self._parse_weather_data(data)

        except requests.RequestException as e:
            raise requests.RequestException(
                f"OpenWeatherMap API request failed: {str(e)}")

    def get_weather_by_coordinates(self, lat: float,
                                   lon: float) -> WeatherData:
        """
        Get weather data by coordinates
        
        Args:
            lat: Latitude
            lon: Longitude
            
        Returns:
            WeatherData object
            
        Raises:
            requests.RequestException: If API request fails
        """
        url = f"{self.base_url}/weather"

        params = {
            'lat': lat,
            'lon': lon,
            'appid': self.api_key,
            'units': 'metric'
        }

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            return self._parse_weather_data(data)

        except requests.RequestException as e:
            raise requests.RequestException(
                f"OpenWeatherMap API request failed: {str(e)}")

    def _parse_weather_data(self, data: Dict) -> WeatherData:
        """Parse OpenWeatherMap API response into WeatherData object"""
        return WeatherData(
            city=data['name'],
            country=data['sys']['country'],
            temperature=data['main']['temp'],
            feels_like=data['main']['feels_like'],
            humidity=data['main']['humidity'],
            pressure=data['main']['pressure'],
            description=data['weather'][0]['description'],
            wind_speed=data['wind']['speed'],
            visibility=data.get('visibility', 0) / 1000,  # Convert to km
            api_source="OpenWeatherMap")
