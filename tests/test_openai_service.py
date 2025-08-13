"""
Unit tests for OpenAI service integration
"""
import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from weather_app.services.openai_service import OpenAIWeatherAssistant


class TestOpenAIWeatherAssistant:
    """Test cases for OpenAI Weather Assistant"""

    def setup_method(self):
        """Set up test fixtures"""
        self.api_key = "test_openai_key"

        # Mock OpenAI client
        with patch(
                'weather_app.services.openai_service.OpenAI') as mock_openai:
            self.mock_client = Mock()
            mock_openai.return_value = self.mock_client
            self.assistant = OpenAIWeatherAssistant(self.api_key)

    def test_init_with_api_key(self):
        """Test initialization with API key"""
        with patch(
                'weather_app.services.openai_service.OpenAI') as mock_openai:
            assistant = OpenAIWeatherAssistant("test_key")
            mock_openai.assert_called_once_with(api_key="test_key")
            assert assistant.model == "gpt-4o-mini"

    def test_init_without_api_key_raises_error(self):
        """Test initialization without API key raises ValueError"""
        with patch.dict('os.environ', {}, clear=True):
            with pytest.raises(ValueError, match="OpenAI API key is required"):
                OpenAIWeatherAssistant(None)

    def test_analyze_user_input_city_name(self):
        """Test user input analysis for city name"""
        # Mock OpenAI response
        mock_response = Mock()
        mock_choice = Mock()
        mock_choice.message.content = json.dumps({
            "input_type": "city_name",
            "location": "Mumbai",
            "country_hint": "IN",
            "confidence": 0.9,
            "needs_clarification": False,
            "clarification_question": None,
            "extracted_info": {
                "city": "Mumbai",
                "state": None,
                "country": "India",
                "postal_code": None,
                "latitude": None,
                "longitude": None
            }
        })
        mock_response.choices = [mock_choice]
        self.mock_client.chat.completions.create.return_value = mock_response

        result = self.assistant.analyze_user_input("Mumbai")

        assert result["input_type"] == "city_name"
        assert result["location"] == "Mumbai"
        assert result["country_hint"] == "IN"
        assert result["confidence"] == 0.9
        assert result["needs_clarification"] is False
        assert result["extracted_info"]["city"] == "Mumbai"

        # Verify OpenAI was called correctly
        self.mock_client.chat.completions.create.assert_called_once()
        call_args = self.mock_client.chat.completions.create.call_args
        assert call_args[1]["model"] == "gpt-4o-mini"
        assert len(call_args[1]["messages"]) == 2

    def test_analyze_user_input_postal_code(self):
        """Test user input analysis for postal code"""
        mock_response = Mock()
        mock_choice = Mock()
        mock_choice.message.content = json.dumps({
            "input_type": "postal_code",
            "location": "400001",
            "country_hint": "IN",
            "confidence": 0.95,
            "needs_clarification": False,
            "clarification_question": None,
            "extracted_info": {
                "city": None,
                "state": None,
                "country": None,
                "postal_code": "400001",
                "latitude": None,
                "longitude": None
            }
        })
        mock_response.choices = [mock_choice]
        self.mock_client.chat.completions.create.return_value = mock_response

        result = self.assistant.analyze_user_input("400001")

        assert result["input_type"] == "postal_code"
        assert result["location"] == "400001"
        assert result["country_hint"] == "IN"
        assert result["confidence"] == 0.95
        assert result["extracted_info"]["postal_code"] == "400001"

    def test_analyze_user_input_ambiguous(self):
        """Test user input analysis for ambiguous input"""
        mock_response = Mock()
        mock_choice = Mock()
        mock_choice.message.content = json.dumps({
            "input_type": "ambiguous",
            "location": "Paris",
            "country_hint": None,
            "confidence": 0.3,
            "needs_clarification": True,
            "clarification_question":
            "Are you looking for Paris, France or Paris, Texas?",
            "extracted_info": {
                "city": "Paris",
                "state": None,
                "country": None,
                "postal_code": None,
                "latitude": None,
                "longitude": None
            }
        })
        mock_response.choices = [mock_choice]
        self.mock_client.chat.completions.create.return_value = mock_response

        result = self.assistant.analyze_user_input("Paris")

        assert result["input_type"] == "ambiguous"
        assert result["needs_clarification"] is True
        assert "Paris, France or Paris, Texas" in result[
            "clarification_question"]
        assert result["confidence"] == 0.3

    def test_analyze_user_input_coordinates(self):
        """Test user input analysis for coordinates"""
        mock_response = Mock()
        mock_choice = Mock()
        mock_choice.message.content = json.dumps({
            "input_type": "coordinates",
            "location": "19.0760, 72.8777",
            "country_hint": None,
            "confidence": 0.95,
            "needs_clarification": False,
            "clarification_question": None,
            "extracted_info": {
                "city": None,
                "state": None,
                "country": None,
                "postal_code": None,
                "latitude": 19.0760,
                "longitude": 72.8777
            }
        })
        mock_response.choices = [mock_choice]
        self.mock_client.chat.completions.create.return_value = mock_response

        result = self.assistant.analyze_user_input("19.0760, 72.8777")

        assert result["input_type"] == "coordinates"
        assert result["extracted_info"]["latitude"] == 19.0760
        assert result["extracted_info"]["longitude"] == 72.8777
        assert result["confidence"] == 0.95

    def test_analyze_user_input_json_parse_error_fallback(self):
        """Test fallback when JSON parsing fails"""
        mock_response = Mock()
        mock_choice = Mock()
        mock_choice.message.content = "Invalid JSON response"
        mock_response.choices = [mock_choice]
        self.mock_client.chat.completions.create.return_value = mock_response

        result = self.assistant.analyze_user_input("Mumbai")

        # Should use fallback analysis
        assert result["input_type"] == "city_name"
        assert result["location"] == "Mumbai"
        assert result["confidence"] == 0.5
        assert result["needs_clarification"] is True

    def test_select_weather_api_openweather_preferred(self):
        """Test API selection favoring OpenWeatherMap"""
        location_info = {
            "input_type": "coordinates",
            "latitude": 19.0760,
            "longitude": 72.8777
        }

        mock_response = Mock()
        mock_choice = Mock()
        mock_choice.message.content = json.dumps({
            "selected_api": "openweather",
            "confidence": 0.9,
            "reasoning":
            "OpenWeatherMap is better for coordinate-based requests",
            "fallback_api": "weatherapi",
            "expected_accuracy": "high"
        })
        mock_response.choices = [mock_choice]
        self.mock_client.chat.completions.create.return_value = mock_response

        result = self.assistant.select_weather_api(location_info, {})

        assert result["selected_api"] == "openweather"
        assert result["confidence"] == 0.9
        assert "coordinate-based" in result["reasoning"]
        assert result["fallback_api"] == "weatherapi"

    def test_select_weather_api_weatherapi_preferred(self):
        """Test API selection favoring WeatherAPI"""
        location_info = {
            "input_type": "city_name",
            "city": "Mumbai",
            "country_hint": "IN"
        }

        mock_response = Mock()
        mock_choice = Mock()
        mock_choice.message.content = json.dumps({
            "selected_api": "weatherapi",
            "confidence": 0.85,
            "reasoning": "WeatherAPI has better coverage for Indian locations",
            "fallback_api": "openweather",
            "expected_accuracy": "high"
        })
        mock_response.choices = [mock_choice]
        self.mock_client.chat.completions.create.return_value = mock_response

        result = self.assistant.select_weather_api(location_info, {})

        assert result["selected_api"] == "weatherapi"
        assert result["confidence"] == 0.85
        assert "Indian locations" in result["reasoning"]

    def test_generate_clarification_question(self):
        """Test clarification question generation"""
        mock_response = Mock()
        mock_choice = Mock()
        mock_choice.message.content = "Could you specify which Paris you're looking for? 🌍"
        mock_response.choices = [mock_choice]
        self.mock_client.chat.completions.create.return_value = mock_response

        result = self.assistant.generate_clarification_question(
            "Paris", "ambiguous")

        assert "Paris" in result
        assert "🌍" in result

        # Verify OpenAI was called with correct parameters
        call_args = self.mock_client.chat.completions.create.call_args
        assert call_args[1]["temperature"] == 0.3
        assert call_args[1]["max_tokens"] == 150

    def test_evaluate_weather_response_positive(self):
        """Test positive weather response evaluation"""
        weather_data = {
            "city": "Mumbai",
            "country": "India",
            "temperature": 28.5,
            "description": "light rain"
        }

        mock_response = Mock()
        mock_choice = Mock()
        mock_choice.message.content = json.dumps({
            "satisfaction_score":
            0.9,
            "is_satisfactory":
            True,
            "issues_found": [],
            "suggestions": [],
            "response_quality":
            "excellent",
            "user_message":
            "Perfect weather data for Mumbai!"
        })
        mock_response.choices = [mock_choice]
        self.mock_client.chat.completions.create.return_value = mock_response

        result = self.assistant.evaluate_weather_response(
            weather_data, "Weather in Mumbai")

        assert result["satisfaction_score"] == 0.9
        assert result["is_satisfactory"] is True
        assert result["response_quality"] == "excellent"
        assert len(result["issues_found"]) == 0

    def test_evaluate_weather_response_with_issues(self):
        """Test weather response evaluation with issues"""
        weather_data = {
            "city": "Delhi",  # User asked for Mumbai
            "country": "India",
            "temperature": 45.0  # Unrealistic temperature
        }

        mock_response = Mock()
        mock_choice = Mock()
        mock_choice.message.content = json.dumps({
            "satisfaction_score":
            0.3,
            "is_satisfactory":
            False,
            "issues_found": ["Wrong city returned", "Unrealistic temperature"],
            "suggestions":
            ["Verify location accuracy", "Check temperature sensors"],
            "response_quality":
            "poor",
            "user_message":
            "The weather data seems incorrect."
        })
        mock_response.choices = [mock_choice]
        self.mock_client.chat.completions.create.return_value = mock_response

        result = self.assistant.evaluate_weather_response(
            weather_data, "Weather in Mumbai")

        assert result["satisfaction_score"] == 0.3
        assert result["is_satisfactory"] is False
        assert result["response_quality"] == "poor"
        assert len(result["issues_found"]) == 2
        assert len(result["suggestions"]) == 2

    def test_openai_api_error_handling(self):
        """Test handling of OpenAI API errors"""
        self.mock_client.chat.completions.create.side_effect = Exception(
            "OpenAI API Error")

        with pytest.raises(Exception, match="OpenAI analysis failed"):
            self.assistant.analyze_user_input("Mumbai")

    def test_fallback_analysis_postal_code(self):
        """Test fallback analysis for postal code"""
        result = self.assistant._fallback_analysis("400001")

        assert result["input_type"] == "postal_code"
        assert result["location"] == "400001"
        assert result["country_hint"] == "IN"
        assert result["confidence"] == 0.7
        assert result["extracted_info"]["postal_code"] == "400001"

    def test_fallback_analysis_coordinates(self):
        """Test fallback analysis for coordinates"""
        result = self.assistant._fallback_analysis("19.0760, 72.8777")

        assert result["input_type"] == "coordinates"
        assert result["extracted_info"]["latitude"] == 19.0760
        assert result["extracted_info"]["longitude"] == 72.8777
        assert result["confidence"] == 0.8

    def test_fallback_analysis_city_name(self):
        """Test fallback analysis for city name"""
        result = self.assistant._fallback_analysis("Mumbai")

        assert result["input_type"] == "city_name"
        assert result["location"] == "Mumbai"
        assert result["confidence"] == 0.5
        assert result["needs_clarification"] is True
        assert result["extracted_info"]["city"] == "Mumbai"

    def test_fallback_api_selection_coordinates(self):
        """Test fallback API selection for coordinates"""
        location_info = {"input_type": "coordinates"}

        result = self.assistant._fallback_api_selection(location_info)

        assert result["selected_api"] == "openweather"
        assert result["confidence"] == 0.8
        assert "coordinate-based" in result["reasoning"]

    def test_fallback_api_selection_indian_location(self):
        """Test fallback API selection for Indian location"""
        location_info = {"input_type": "city_name", "country_hint": "IN"}

        result = self.assistant._fallback_api_selection(location_info)

        assert result["selected_api"] == "weatherapi"
        assert result["confidence"] == 0.7
        assert "Indian locations" in result["reasoning"]
