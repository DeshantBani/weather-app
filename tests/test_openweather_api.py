"""
Unit tests for OpenWeatherMap API client
"""
import pytest
import requests
from unittest.mock import Mock, patch
from weather_app.api.openweather import OpenWeatherMapAPI
from weather_app.models.weather import WeatherData


class TestOpenWeatherMapAPI:
    """Test cases for OpenWeatherMap API client"""

    def setup_method(self):
        """Set up test fixtures"""
        self.api_key = "test_api_key"
        self.client = OpenWeatherMapAPI(self.api_key)

    def test_init_with_api_key(self):
        """Test initialization with API key"""
        client = OpenWeatherMapAPI("test_key")
        assert client.api_key == "test_key"
        assert client.base_url == "https://api.openweathermap.org/data/2.5"

    def test_init_without_api_key_raises_error(self):
        """Test initialization without API key raises ValueError"""
        with pytest.raises(ValueError,
                           match="OpenWeatherMap API key is required"):
            OpenWeatherMapAPI(None)

    @patch('weather_app.api.openweather.requests.get')
    def test_get_weather_by_city_success(self, mock_get):
        """Test successful weather data retrieval by city"""
        # Mock response data
        mock_response_data = {
            'name': 'Mumbai',
            'sys': {
                'country': 'IN'
            },
            'main': {
                'temp': 28.5,
                'feels_like': 32.1,
                'humidity': 85,
                'pressure': 1013.25
            },
            'weather': [{
                'description': 'light rain'
            }],
            'wind': {
                'speed': 3.5
            },
            'visibility': 8000
        }

        # Configure mock
        mock_response = Mock()
        mock_response.json.return_value = mock_response_data
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        # Test the method
        result = self.client.get_weather_by_city("Mumbai", "IN")

        # Assertions
        assert isinstance(result, WeatherData)
        assert result.city == "Mumbai"
        assert result.country == "IN"
        assert result.temperature == 28.5
        assert result.feels_like == 32.1
        assert result.humidity == 85
        assert result.pressure == 1013.25
        assert result.description == "light rain"
        assert result.wind_speed == 3.5
        assert result.visibility == 8.0  # Converted from meters to km
        assert result.api_source == "OpenWeatherMap"

        # Verify API call
        mock_get.assert_called_once()
        call_args = mock_get.call_args
        assert "q=Mumbai,IN" in str(call_args)
        assert f"appid={self.api_key}" in str(call_args)

    @patch('weather_app.api.openweather.requests.get')
    def test_get_weather_by_city_not_found(self, mock_get):
        """Test weather data retrieval for non-existent city"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        with pytest.raises(ValueError,
                           match="City 'NonExistentCity' not found"):
            self.client.get_weather_by_city("NonExistentCity")

    @patch('weather_app.api.openweather.requests.get')
    def test_get_weather_by_city_api_error(self, mock_get):
        """Test handling of API errors"""
        mock_get.side_effect = requests.RequestException("API Error")

        with pytest.raises(requests.RequestException,
                           match="OpenWeatherMap API request failed"):
            self.client.get_weather_by_city("Mumbai")

    @patch('weather_app.api.openweather.requests.get')
    def test_get_weather_by_coordinates_success(self, mock_get):
        """Test successful weather data retrieval by coordinates"""
        mock_response_data = {
            'name': 'Mumbai',
            'sys': {
                'country': 'IN'
            },
            'main': {
                'temp': 29.0,
                'feels_like': 33.0,
                'humidity': 80,
                'pressure': 1012.0
            },
            'weather': [{
                'description': 'clear sky'
            }],
            'wind': {
                'speed': 2.5
            },
            'visibility': 10000
        }

        mock_response = Mock()
        mock_response.json.return_value = mock_response_data
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = self.client.get_weather_by_coordinates(19.0760, 72.8777)

        assert isinstance(result, WeatherData)
        assert result.city == "Mumbai"
        assert result.temperature == 29.0
        assert result.api_source == "OpenWeatherMap"

        # Verify coordinates were passed correctly
        call_args = mock_get.call_args
        assert "lat=19.0760" in str(call_args)
        assert "lon=72.8777" in str(call_args)

    @patch('weather_app.api.openweather.requests.get')
    def test_get_weather_by_coordinates_api_error(self, mock_get):
        """Test handling of API errors for coordinates"""
        mock_get.side_effect = requests.RequestException("Network Error")

        with pytest.raises(requests.RequestException,
                           match="OpenWeatherMap API request failed"):
            self.client.get_weather_by_coordinates(19.0760, 72.8777)

    def test_parse_weather_data(self):
        """Test weather data parsing"""
        raw_data = {
            'name': 'Delhi',
            'sys': {
                'country': 'IN'
            },
            'main': {
                'temp': 25.0,
                'feels_like': 28.0,
                'humidity': 60,
                'pressure': 1010.0
            },
            'weather': [{
                'description': 'partly cloudy'
            }],
            'wind': {
                'speed': 4.0
            },
            'visibility': 5000
        }

        result = self.client._parse_weather_data(raw_data)

        assert result.city == "Delhi"
        assert result.country == "IN"
        assert result.temperature == 25.0
        assert result.feels_like == 28.0
        assert result.humidity == 60
        assert result.pressure == 1010.0
        assert result.description == "partly cloudy"
        assert result.wind_speed == 4.0
        assert result.visibility == 5.0
        assert result.api_source == "OpenWeatherMap"

    def test_parse_weather_data_missing_visibility(self):
        """Test weather data parsing with missing visibility data"""
        raw_data = {
            'name': 'Chennai',
            'sys': {
                'country': 'IN'
            },
            'main': {
                'temp': 30.0,
                'feels_like': 35.0,
                'humidity': 75,
                'pressure': 1008.0
            },
            'weather': [{
                'description': 'thunderstorm'
            }],
            'wind': {
                'speed': 6.0
            }
            # No visibility field
        }

        result = self.client._parse_weather_data(raw_data)

        assert result.visibility == 0.0  # Default value when missing
        assert result.city == "Chennai"
        assert result.temperature == 30.0
