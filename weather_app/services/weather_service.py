"""
AI-powered weather service that uses OpenAI for intelligent decision making
"""
import re
from typing import Optional, Dict, Any, Tuple
from ..api.openweather import OpenWeatherMapAPI
from ..api.weatherapi import WeatherAPIClient
from ..api.postal_service import PostalCodeService
from ..models.weather import WeatherData, LocationData
from .api_selector import AIAPISelector, APIType


class AIWeatherService:
    """AI-powered weather service using OpenAI for intelligent decisions"""

    def __init__(self,
                 openweather_key: Optional[str] = None,
                 weatherapi_key: Optional[str] = None,
                 openai_key: Optional[str] = None):
        # Initialize API clients
        self.openweather_client = OpenWeatherMapAPI(
            openweather_key) if openweather_key else None
        self.weatherapi_client = WeatherAPIClient(
            weatherapi_key) if weatherapi_key else None
        self.postal_service = PostalCodeService()

        # Initialize AI-powered API selector
        self.ai_selector = AIAPISelector(openai_key)

        # Conversation state for multi-turn interactions
        self.conversation_state = {}

        # Validate that at least one weather API is available
        if not self.openweather_client and not self.weatherapi_client:
            raise ValueError("At least one weather API key must be provided")

    def process_weather_request(self,
                                user_input: str,
                                session_id: str = "default") -> Dict[str, Any]:
        """
        Process a weather request using AI for intelligent decision making
        
        Args:
            user_input: User's input string
            session_id: Session identifier for conversation tracking
            
        Returns:
            Dictionary with response information
        """
        try:
            # Step 1: Analyze user input with AI
            analysis_result = self.ai_selector.analyze_and_select_api(
                user_input)

            # Step 2: Handle non-weather requests
            if analysis_result.get('is_non_weather_request', False):
                # Clear any conversation state
                if session_id in self.conversation_state:
                    del self.conversation_state[session_id]

                return {
                    'status':
                    'non_weather_handled',
                    'message':
                    analysis_result.get(
                        'message', 'This is not a weather-related request.'),
                    'confidence':
                    analysis_result.get('confidence', 0.8),
                    'is_weather_request':
                    False
                }

            # Step 3: Handle climate general requests
            if analysis_result.get('is_climate_general_request', False):
                # Clear any conversation state
                if session_id in self.conversation_state:
                    del self.conversation_state[session_id]

                return {
                    'status':
                    'climate_general_handled',
                    'message':
                    analysis_result.get(
                        'message', 'Climate/location information provided.'),
                    'confidence':
                    analysis_result.get('confidence', 0.8),
                    'is_weather_request':
                    None,
                    'offers_weather_followup':
                    analysis_result.get('analysis',
                                        {}).get('offers_weather_followup',
                                                True)
                }

            # Step 4: Check if clarification is needed
            if analysis_result.get('needs_clarification', False):
                clarification_question = analysis_result.get(
                    'clarification_question')

                # Store context for follow-up
                self.conversation_state[session_id] = {
                    'original_input': user_input,
                    'analysis': analysis_result.get('analysis', {}),
                    'waiting_for_clarification': True
                }

                return {
                    'status': 'needs_clarification',
                    'message': clarification_question,
                    'requires_response': True,
                    'confidence': analysis_result.get('confidence', 0.5)
                }

            # Step 4: Extract location information
            analysis = analysis_result.get('analysis', {})
            location_info = self._extract_location_from_analysis(analysis)

            # Step 5: Get weather data using selected API
            selected_api = analysis_result.get('selected_api')
            weather_data = self._get_weather_with_selected_api(
                selected_api, location_info)

            # Step 6: Evaluate response quality with AI
            evaluation = self.ai_selector.evaluate_api_response(
                weather_data, user_input, selected_api)

            # Step 7: Clear conversation state on success
            if session_id in self.conversation_state:
                del self.conversation_state[session_id]

            return {
                'status':
                'success',
                'weather_data':
                weather_data,
                'api_used':
                selected_api.value,
                'confidence':
                analysis_result.get('confidence', 0.5),
                'reasoning':
                analysis_result.get('reasoning', ''),
                'evaluation':
                evaluation,
                'message':
                evaluation.get('user_message',
                               'Weather data retrieved successfully!')
            }

        except Exception as e:
            # Clear conversation state on error
            if session_id in self.conversation_state:
                del self.conversation_state[session_id]

            return {
                'status': 'error',
                'message': f"Sorry, I couldn't get weather data: {str(e)}",
                'error_details': str(e)
            }

    def handle_clarification_response(
            self,
            clarification_response: str,
            session_id: str = "default") -> Dict[str, Any]:
        """
        Handle user's response to a clarification question
        
        Args:
            clarification_response: User's clarification response
            session_id: Session identifier
            
        Returns:
            Dictionary with response information
        """
        if session_id not in self.conversation_state:
            return {
                'status':
                'error',
                'message':
                "No active conversation found. Please start a new weather request."
            }

        conversation = self.conversation_state[session_id]
        original_input = conversation.get('original_input', '')

        # Combine original input with clarification
        combined_input = f"{original_input} {clarification_response}"

        # Clear the waiting state
        del self.conversation_state[session_id]

        # Process the combined request
        return self.process_weather_request(combined_input, session_id)

    def get_weather_simple(self,
                           location_input: str,
                           country_code: str = "IN") -> WeatherData:
        """
        Simple weather getter for backward compatibility
        
        Args:
            location_input: City name or postal code
            country_code: Country code (default: IN for India)
            
        Returns:
            WeatherData object
        """
        # Use AI processing but return only weather data
        result = self.process_weather_request(
            f"{location_input} {country_code}")

        if result['status'] == 'success':
            return result['weather_data']
        elif result['status'] == 'needs_clarification':
            # For simple mode, make assumptions and retry
            assumed_input = f"{location_input} {country_code}"
            retry_result = self.process_weather_request(assumed_input)
            if retry_result['status'] == 'success':
                return retry_result['weather_data']
            else:
                raise ValueError(f"Could not get weather for {location_input}")
        else:
            raise ValueError(result.get('message', 'Weather request failed'))

    def _extract_location_from_analysis(
            self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Extract location information from AI analysis"""
        extracted_info = analysis.get('extracted_info', {})
        input_type = analysis.get('input_type', 'city_name')

        location_info = {
            'request_type': input_type,
            'original_input': analysis.get('location', ''),
            'country_hint': analysis.get('country_hint', 'IN')
        }

        # Add specific location data based on type
        if input_type == 'coordinates':
            location_info.update({
                'latitude': extracted_info.get('latitude'),
                'longitude': extracted_info.get('longitude')
            })
        elif input_type == 'postal_code':
            postal_code = extracted_info.get('postal_code')
            if postal_code:
                try:
                    # Get city from postal code
                    postal_info = self.postal_service.get_city_from_postal_code(
                        postal_code, location_info['country_hint'])
                    location_info.update({
                        'city': postal_info['city'],
                        'state': postal_info.get('state'),
                        'country': postal_info['country'],
                        'postal_code': postal_code
                    })
                except Exception:
                    # Fallback to treating as city name
                    location_info.update({
                        'city': postal_code,
                        'request_type': 'city_name'
                    })
        else:  # city_name or other
            location_info.update({
                'city':
                extracted_info.get('city', analysis.get('location', '')),
                'state':
                extracted_info.get('state'),
                'country':
                extracted_info.get('country', location_info['country_hint'])
            })

        return location_info

    def _get_weather_with_selected_api(
            self, api_type: APIType, location_info: Dict[str,
                                                         Any]) -> WeatherData:
        """
        Get weather data using the AI-selected API
        
        Args:
            api_type: Selected API type
            location_info: Location information
            
        Returns:
            WeatherData object
        """
        request_type = location_info.get('request_type', 'city_name')

        try:
            if request_type == 'coordinates':
                return self._get_weather_by_coordinates(
                    api_type, location_info['latitude'],
                    location_info['longitude'])
            else:
                return self._get_weather_by_city(
                    api_type,
                    location_info.get('city', location_info['original_input']),
                    location_info.get('country',
                                      location_info.get('country_hint', 'IN')))
        except Exception as primary_error:
            # Try fallback API
            fallback_api = APIType.WEATHERAPI if api_type == APIType.OPENWEATHER else APIType.OPENWEATHER

            try:
                if request_type == 'coordinates':
                    return self._get_weather_by_coordinates(
                        fallback_api, location_info['latitude'],
                        location_info['longitude'])
                else:
                    return self._get_weather_by_city(
                        fallback_api,
                        location_info.get('city',
                                          location_info['original_input']),
                        location_info.get(
                            'country', location_info.get('country_hint',
                                                         'IN')))
            except Exception:
                # Both APIs failed, raise original error
                raise primary_error

    def _get_weather_by_city(self, api_type: APIType, city: str,
                             country: str) -> WeatherData:
        """Get weather by city using specified API"""
        if api_type == APIType.OPENWEATHER and self.openweather_client:
            return self.openweather_client.get_weather_by_city(city, country)
        elif api_type == APIType.WEATHERAPI and self.weatherapi_client:
            return self.weatherapi_client.get_weather_by_city(city, country)
        else:
            # Fallback to available API
            if self.openweather_client:
                return self.openweather_client.get_weather_by_city(
                    city, country)
            elif self.weatherapi_client:
                return self.weatherapi_client.get_weather_by_city(
                    city, country)
            else:
                raise Exception("No weather APIs available")

    def _get_weather_by_coordinates(self, api_type: APIType, lat: float,
                                    lon: float) -> WeatherData:
        """Get weather by coordinates using specified API"""
        if api_type == APIType.OPENWEATHER and self.openweather_client:
            return self.openweather_client.get_weather_by_coordinates(lat, lon)
        elif api_type == APIType.WEATHERAPI and self.weatherapi_client:
            return self.weatherapi_client.get_weather_by_coordinates(lat, lon)
        else:
            # Fallback to available API
            if self.openweather_client:
                return self.openweather_client.get_weather_by_coordinates(
                    lat, lon)
            elif self.weatherapi_client:
                return self.weatherapi_client.get_weather_by_coordinates(
                    lat, lon)
            else:
                raise Exception("No weather APIs available")

    def get_conversation_status(self,
                                session_id: str = "default") -> Dict[str, Any]:
        """Get the current conversation status"""
        if session_id in self.conversation_state:
            state = self.conversation_state[session_id]
            return {
                'has_active_conversation':
                True,
                'waiting_for_clarification':
                state.get('waiting_for_clarification', False),
                'original_input':
                state.get('original_input', '')
            }
        else:
            return {
                'has_active_conversation': False,
                'waiting_for_clarification': False
            }

    def clear_conversation(self, session_id: str = "default"):
        """Clear conversation state for a session"""
        if session_id in self.conversation_state:
            del self.conversation_state[session_id]

    def get_api_usage_stats(self) -> Dict[str, Any]:
        """Get comprehensive API usage statistics"""
        return self.ai_selector.get_usage_statistics()

    def validate_postal_code(self,
                             postal_code: str,
                             country_code: str = "IN") -> bool:
        """Validate a postal code"""
        return self.postal_service.is_valid_postal_code(
            postal_code, country_code)


# Backward compatibility alias
WeatherService = AIWeatherService
