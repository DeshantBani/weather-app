"""
WeatherAPI client for fetching weather data
"""
import requests
import os
from typing import Dict, Optional
from ..models.weather import WeatherData


class WeatherAPIClient:
    """Client for WeatherAPI.com"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('WEATHERAPI_KEY')
        self.base_url = "https://api.weatherapi.com/v1"

        if not self.api_key:
            raise ValueError("WeatherAPI key is required")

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
        url = f"{self.base_url}/current.json"

        params = {'key': self.api_key, 'q': query, 'aqi': 'no'}

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if 'error' in data:
                raise ValueError(
                    f"City '{city}' not found: {data['error']['message']}")

            return self._parse_weather_data(data)

        except requests.RequestException as e:
            raise requests.RequestException(
                f"WeatherAPI request failed: {str(e)}")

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
        url = f"{self.base_url}/current.json"

        params = {'key': self.api_key, 'q': f"{lat},{lon}", 'aqi': 'no'}

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if 'error' in data:
                raise ValueError(
                    f"Location not found: {data['error']['message']}")

            return self._parse_weather_data(data)

        except requests.RequestException as e:
            raise requests.RequestException(
                f"WeatherAPI request failed: {str(e)}")

    def _parse_weather_data(self, data: Dict) -> WeatherData:
        """Parse WeatherAPI response into WeatherData object"""
        location = data['location']
        current = data['current']

        return WeatherData(
            city=location['name'],
            country=location['country'],
            temperature=current['temp_c'],
            feels_like=current['feelslike_c'],
            humidity=current['humidity'],
            pressure=current['pressure_mb'],
            description=current['condition']['text'],
            wind_speed=current['wind_kph'] / 3.6,  # Convert to m/s
            visibility=current['vis_km'],
            api_source="WeatherAPI")
