"""
Unit tests for WeatherAPI client
"""
import pytest
import requests
from unittest.mock import Mock, patch
from weather_app.api.weatherapi import WeatherAPIClient
from weather_app.models.weather import WeatherData


class TestWeatherAPIClient:
    """Test cases for WeatherAPI client"""

    def setup_method(self):
        """Set up test fixtures"""
        self.api_key = "test_api_key"
        self.client = WeatherAPIClient(self.api_key)

    def test_init_with_api_key(self):
        """Test initialization with API key"""
        client = WeatherAPIClient("test_key")
        assert client.api_key == "test_key"
        assert client.base_url == "https://api.weatherapi.com/v1"

    def test_init_without_api_key_raises_error(self):
        """Test initialization without API key raises ValueError"""
        with pytest.raises(ValueError, match="WeatherAPI key is required"):
            WeatherAPIClient(None)

    @patch('weather_app.api.weatherapi.requests.get')
    def test_get_weather_by_city_success(self, mock_get):
        """Test successful weather data retrieval by city"""
        mock_response_data = {
            'location': {
                'name': 'Mumbai',
                'country': 'India'
            },
            'current': {
                'temp_c': 28.5,
                'feelslike_c': 32.1,
                'humidity': 85,
                'pressure_mb': 1013.25,
                'condition': {
                    'text': 'Light rain'
                },
                'wind_kph': 12.6,  # Will be converted to m/s
                'vis_km': 8.0
            }
        }

        mock_response = Mock()
        mock_response.json.return_value = mock_response_data
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = self.client.get_weather_by_city("Mumbai", "IN")

        assert isinstance(result, WeatherData)
        assert result.city == "Mumbai"
        assert result.country == "India"
        assert result.temperature == 28.5
        assert result.feels_like == 32.1
        assert result.humidity == 85
        assert result.pressure == 1013.25
        assert result.description == "Light rain"
        assert result.wind_speed == pytest.approx(3.5,
                                                  rel=1e-1)  # 12.6 km/h to m/s
        assert result.visibility == 8.0
        assert result.api_source == "WeatherAPI"

        # Verify API call
        mock_get.assert_called_once()
        call_args = mock_get.call_args
        assert "q=Mumbai,IN" in str(call_args)
        assert f"key={self.api_key}" in str(call_args)

    @patch('weather_app.api.weatherapi.requests.get')
    def test_get_weather_by_city_with_error_response(self, mock_get):
        """Test weather data retrieval with error in response"""
        mock_response_data = {
            'error': {
                'message': 'No matching location found.'
            }
        }

        mock_response = Mock()
        mock_response.json.return_value = mock_response_data
        mock_response.status_code = 400
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        with pytest.raises(ValueError, match="City 'NonExistent' not found"):
            self.client.get_weather_by_city("NonExistent")

    @patch('weather_app.api.weatherapi.requests.get')
    def test_get_weather_by_city_api_error(self, mock_get):
        """Test handling of API errors"""
        mock_get.side_effect = requests.RequestException("Connection error")

        with pytest.raises(requests.RequestException,
                           match="WeatherAPI request failed"):
            self.client.get_weather_by_city("Mumbai")

    @patch('weather_app.api.weatherapi.requests.get')
    def test_get_weather_by_coordinates_success(self, mock_get):
        """Test successful weather data retrieval by coordinates"""
        mock_response_data = {
            'location': {
                'name': 'Delhi',
                'country': 'India'
            },
            'current': {
                'temp_c': 25.0,
                'feelslike_c': 28.0,
                'humidity': 60,
                'pressure_mb': 1010.0,
                'condition': {
                    'text': 'Clear'
                },
                'wind_kph': 14.4,  # 4.0 m/s
                'vis_km': 10.0
            }
        }

        mock_response = Mock()
        mock_response.json.return_value = mock_response_data
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = self.client.get_weather_by_coordinates(28.6139, 77.2090)

        assert isinstance(result, WeatherData)
        assert result.city == "Delhi"
        assert result.temperature == 25.0
        assert result.wind_speed == pytest.approx(4.0, rel=1e-1)
        assert result.api_source == "WeatherAPI"

        # Verify coordinates were passed correctly
        call_args = mock_get.call_args
        assert "q=28.6139,77.2090" in str(call_args)

    @patch('weather_app.api.weatherapi.requests.get')
    def test_get_weather_by_coordinates_with_error(self, mock_get):
        """Test coordinates request with error response"""
        mock_response_data = {'error': {'message': 'Invalid coordinates'}}

        mock_response = Mock()
        mock_response.json.return_value = mock_response_data
        mock_response.status_code = 400
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        with pytest.raises(ValueError, match="Location not found"):
            self.client.get_weather_by_coordinates(999.0, 999.0)

    def test_parse_weather_data(self):
        """Test weather data parsing"""
        raw_data = {
            'location': {
                'name': 'Bangalore',
                'country': 'India'
            },
            'current': {
                'temp_c': 22.0,
                'feelslike_c': 24.0,
                'humidity': 70,
                'pressure_mb': 1015.0,
                'condition': {
                    'text': 'Partly cloudy'
                },
                'wind_kph': 18.0,  # 5.0 m/s
                'vis_km': 6.0
            }
        }

        result = self.client._parse_weather_data(raw_data)

        assert result.city == "Bangalore"
        assert result.country == "India"
        assert result.temperature == 22.0
        assert result.feels_like == 24.0
        assert result.humidity == 70
        assert result.pressure == 1015.0
        assert result.description == "Partly cloudy"
        assert result.wind_speed == pytest.approx(5.0, rel=1e-1)
        assert result.visibility == 6.0
        assert result.api_source == "WeatherAPI"

    def test_wind_speed_conversion(self):
        """Test wind speed conversion from km/h to m/s"""
        raw_data = {
            'location': {
                'name': 'Test City',
                'country': 'Test Country'
            },
            'current': {
                'temp_c': 20.0,
                'feelslike_c': 20.0,
                'humidity': 50,
                'pressure_mb': 1000.0,
                'condition': {
                    'text': 'Test'
                },
                'wind_kph': 36.0,  # Should convert to 10.0 m/s
                'vis_km': 10.0
            }
        }

        result = self.client._parse_weather_data(raw_data)
        assert result.wind_speed == pytest.approx(10.0, rel=1e-1)
