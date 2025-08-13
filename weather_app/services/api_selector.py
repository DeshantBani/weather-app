"""
AI-powered API selector service using OpenAI for intelligent decision making
"""
import re
from enum import Enum
from typing import Dict, Any, List, Optional
import random
from .openai_service import OpenAIWeatherAssistant


class APIType(Enum):
    """Available weather API types"""
    OPENWEATHER = "openweather"
    WEATHERAPI = "weatherapi"


class AIAPISelector:
    """AI-powered service to select the best API for weather requests using OpenAI"""

    def __init__(self, openai_key: Optional[str] = None):
        # Initialize OpenAI assistant
        self.ai_assistant = OpenAIWeatherAssistant(openai_key)

        # API capabilities information for OpenAI decision making
        self.api_capabilities = {
            'openweather': {
                'good_for': [
                    'coordinates', 'international_locations',
                    'detailed_meteorology'
                ],
                'reliability':
                0.9,
                'response_time':
                0.8,
                'coverage': {
                    'global': 'excellent',
                    'india': 'good',
                    'us': 'excellent',
                    'europe': 'excellent'
                },
                'features':
                ['detailed_pressure', 'uv_index', 'historical_data'],
                'data_accuracy':
                'high',
                'postal_code_support':
                'limited'
            },
            'weatherapi': {
                'good_for':
                ['city_search', 'detailed_conditions', 'postal_codes'],
                'reliability': 0.85,
                'response_time': 0.9,
                'coverage': {
                    'global': 'good',
                    'india': 'excellent',
                    'us': 'good',
                    'europe': 'good'
                },
                'features':
                ['air_quality', 'detailed_description', 'astronomy'],
                'data_accuracy': 'high',
                'postal_code_support': 'excellent'
            }
        }

        # API usage tracking
        self.api_usage_count = {APIType.OPENWEATHER: 0, APIType.WEATHERAPI: 0}

        # Track AI decision accuracy
        self.ai_decisions = []

    def analyze_and_select_api(self, user_input: str) -> Dict[str, Any]:
        """
        Analyze user input and select the best API using OpenAI
        
        Args:
            user_input: Raw user input string
            
        Returns:
            Dictionary with analysis results and API selection
        """
        try:
            # Step 1: Analyze user input with OpenAI
            analysis = self.ai_assistant.analyze_user_input(user_input)

            # Step 2: Handle non-weather requests
            if analysis.get('is_weather_request') == False:
                return {
                    'needs_clarification':
                    False,
                    'is_non_weather_request':
                    True,
                    'analysis':
                    analysis,
                    'selected_api':
                    None,
                    'message':
                    analysis.get('user_message',
                                 'This is not a weather request.'),
                    'confidence':
                    analysis.get('confidence', 0.8)
                }

            # Step 3: Handle climate general requests
            if analysis.get('intent') == 'climate_general':
                return {
                    'needs_clarification':
                    False,
                    'is_climate_general_request':
                    True,
                    'analysis':
                    analysis,
                    'selected_api':
                    None,
                    'message':
                    analysis.get('user_message',
                                 'Climate/location information provided.'),
                    'confidence':
                    analysis.get('confidence', 0.8)
                }

            # Step 4: Handle unclear intent requests
            if analysis.get('intent') == 'unclear':
                return {
                    'needs_clarification':
                    True,
                    'clarification_question':
                    analysis.get('clarification_question',
                                 analysis.get('user_message')),
                    'analysis':
                    analysis,
                    'selected_api':
                    None,
                    'confidence':
                    analysis.get('confidence', 0.5)
                }

            # Step 5: Check if weather analysis needs clarification
            if analysis.get('needs_clarification', False):
                return {
                    'needs_clarification':
                    True,
                    'clarification_question':
                    analysis.get('clarification_question'),
                    'analysis':
                    analysis,
                    'selected_api':
                    None,
                    'confidence':
                    analysis.get('confidence', 0.5)
                }

            # Step 6: Select API using OpenAI (only for weather requests)
            api_selection = self.ai_assistant.select_weather_api(
                analysis, self.api_capabilities)

            # Step 6: Convert API name to enum
            selected_api_name = api_selection.get('selected_api',
                                                  'openweather')
            selected_api = (APIType.OPENWEATHER if selected_api_name
                            == 'openweather' else APIType.WEATHERAPI)

            # Step 7: Apply load balancing if needed
            selected_api = self._apply_load_balancing(
                selected_api, api_selection.get('confidence', 0.5))

            # Step 8: Update usage statistics
            self.api_usage_count[selected_api] += 1

            # Step 9: Track decision for learning
            decision_record = {
                'user_input': user_input,
                'analysis': analysis,
                'api_selection': api_selection,
                'final_api': selected_api.value,
                'timestamp': None  # Would be set in production
            }
            self.ai_decisions.append(decision_record)

            return {
                'needs_clarification':
                False,
                'is_non_weather_request':
                False,
                'is_climate_general_request':
                False,
                'selected_api':
                selected_api,
                'analysis':
                analysis,
                'api_selection':
                api_selection,
                'confidence':
                api_selection.get('confidence', 0.5),
                'reasoning':
                api_selection.get('reasoning',
                                  'AI-selected based on request type')
            }

        except Exception as e:
            # Fallback to rule-based selection if AI fails
            print(f"⚠️  AI selection failed, using fallback: {e}")
            return self._fallback_selection(user_input)

    def evaluate_api_response(self, weather_data: Dict, user_request: str,
                              selected_api: APIType) -> Dict[str, Any]:
        """
        Evaluate the API response using OpenAI
        
        Args:
            weather_data: Weather data returned from API
            user_request: Original user request
            selected_api: API that was used
            
        Returns:
            Evaluation results
        """
        try:
            # Convert weather data to dict if it's a WeatherData object
            if hasattr(weather_data, 'to_dict'):
                weather_dict = weather_data.to_dict()
            else:
                weather_dict = weather_data

            # Get OpenAI evaluation
            evaluation = self.ai_assistant.evaluate_weather_response(
                weather_dict, user_request)

            # Track API performance
            self._track_api_performance(selected_api, evaluation)

            return evaluation

        except Exception as e:
            # Fallback evaluation
            return {
                'satisfaction_score': 0.7,
                'is_satisfactory': True,
                'issues_found': [],
                'suggestions': [],
                'response_quality': 'acceptable',
                'user_message': 'Weather data retrieved successfully!',
                'evaluation_error': str(e)
            }

    def get_clarification_question(self, user_input: str,
                                   analysis: Dict[str, Any]) -> str:
        """
        Generate an intelligent clarification question using OpenAI
        
        Args:
            user_input: Original user input
            analysis: Analysis results from OpenAI
            
        Returns:
            Clarification question string
        """
        try:
            ambiguity_type = analysis.get('input_type', 'ambiguous')
            return self.ai_assistant.generate_clarification_question(
                user_input, ambiguity_type)
        except Exception as e:
            # Fallback question
            return f"Could you please clarify the location '{user_input}'? For example, which country or state is it in? 🌍"

    def _apply_load_balancing(self, preferred_api: APIType,
                              confidence: float) -> APIType:
        """Apply intelligent load balancing based on confidence and usage"""

        # Get usage counts
        openweather_usage = self.api_usage_count[APIType.OPENWEATHER]
        weatherapi_usage = self.api_usage_count[APIType.WEATHERAPI]

        # Calculate usage imbalance
        total_requests = openweather_usage + weatherapi_usage
        if total_requests == 0:
            return preferred_api

        usage_difference = abs(openweather_usage - weatherapi_usage)
        imbalance_ratio = usage_difference / total_requests

        # If confidence is low and there's significant imbalance, consider load balancing
        if confidence < 0.7 and imbalance_ratio > 0.3 and total_requests > 5:
            less_used_api = (APIType.OPENWEATHER if openweather_usage
                             < weatherapi_usage else APIType.WEATHERAPI)

            # Use less utilized API with probability inversely related to confidence
            balance_probability = (
                1 - confidence) * 0.5  # Max 50% chance when confidence is 0
            if random.random() < balance_probability:
                return less_used_api

        return preferred_api

    def _track_api_performance(self, api: APIType, evaluation: Dict[str, Any]):
        """Track API performance for future decision making"""
        # In a production system, this would update a performance database
        performance_score = evaluation.get('satisfaction_score', 0.5)

        # Simple performance tracking (could be expanded)
        if not hasattr(self, 'api_performance'):
            self.api_performance = {
                APIType.OPENWEATHER: [],
                APIType.WEATHERAPI: []
            }

        self.api_performance[api].append(performance_score)

        # Keep only last 100 scores for memory efficiency
        if len(self.api_performance[api]) > 100:
            self.api_performance[api] = self.api_performance[api][-100:]

    def _fallback_selection(self, user_input: str) -> Dict[str, Any]:
        """Fallback selection method when AI fails"""
        user_input = user_input.strip().lower()

        # Simple rule-based fallback
        if user_input.isdigit() and len(user_input) == 6:
            # Looks like Indian postal code
            selected_api = APIType.WEATHERAPI
            reasoning = "Postal code detected, WeatherAPI preferred for postal code lookup"
        elif any(city in user_input for city in
                 ['mumbai', 'delhi', 'bangalore', 'chennai', 'kolkata']):
            # Indian cities
            selected_api = APIType.WEATHERAPI
            reasoning = "Indian city detected, WeatherAPI preferred for local coverage"
        else:
            # Default to OpenWeatherMap
            selected_api = APIType.OPENWEATHER
            reasoning = "Default selection: OpenWeatherMap for general weather data"

        self.api_usage_count[selected_api] += 1

        return {
            'needs_clarification': False,
            'selected_api': selected_api,
            'analysis': {
                'input_type': 'unknown',
                'location': user_input,
                'confidence': 0.5
            },
            'api_selection': {
                'selected_api':
                selected_api.value,
                'confidence':
                0.5,
                'reasoning':
                reasoning,
                'fallback_api':
                APIType.WEATHERAPI.value if selected_api == APIType.OPENWEATHER
                else APIType.OPENWEATHER.value
            },
            'confidence': 0.5,
            'reasoning': reasoning,
            'fallback_used': True
        }

    def get_usage_statistics(self) -> Dict[str, Any]:
        """Get comprehensive usage statistics including AI performance"""
        basic_stats = {
            'openweather': self.api_usage_count[APIType.OPENWEATHER],
            'weatherapi': self.api_usage_count[APIType.WEATHERAPI],
            'total': sum(self.api_usage_count.values())
        }

        # Add AI performance metrics
        if hasattr(self, 'api_performance'):
            for api, scores in self.api_performance.items():
                if scores:
                    api_name = api.value
                    basic_stats[f'{api_name}_avg_satisfaction'] = sum(
                        scores) / len(scores)
                    basic_stats[f'{api_name}_total_evaluations'] = len(scores)

        basic_stats['ai_decisions_made'] = len(self.ai_decisions)

        return basic_stats

    def reset_usage_statistics(self):
        """Reset all usage statistics and performance tracking"""
        self.api_usage_count = {APIType.OPENWEATHER: 0, APIType.WEATHERAPI: 0}
        self.ai_decisions = []
        if hasattr(self, 'api_performance'):
            self.api_performance = {
                APIType.OPENWEATHER: [],
                APIType.WEATHERAPI: []
            }
