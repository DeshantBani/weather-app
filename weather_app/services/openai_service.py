"""
OpenAI service for intelligent decision making in weather application
"""
import os
import json
from typing import Dict, List, Optional, Tuple
from openai import OpenAI


class OpenAIWeatherAssistant:
    """OpenAI assistant for weather application decision making"""

    def __init__(self, api_key: Optional[str] = None):
        self.client = OpenAI(api_key=api_key or os.getenv('OPENAI_API_KEY'))
        self.model = "gpt-4o-mini"

        if not (api_key or os.getenv('OPENAI_API_KEY')):
            raise ValueError("OpenAI API key is required")

    def classify_intent(self, user_input: str) -> Dict[str, any]:
        """
        Classify user intent to determine if they want weather information or something else
        
        Args:
            user_input: Raw user input string
            
        Returns:
            Dictionary with intent classification results
        """
        # Pre-check for obvious postal codes
        user_input_stripped = user_input.strip()
        if user_input_stripped.isdigit() and len(user_input_stripped) == 6:
            return {
                "intent": "weather",
                "confidence": 0.9,
                "reasoning":
                "6-digit number detected as Indian postal code - weather intent",
                "suggested_action": "proceed_weather"
            }

        system_prompt = """You are an intent classifier for a weather and climate assistant. Your job is to determine the user's intent from their input.

Analyze the user's input and return a JSON response with this structure:
{
    "intent": "weather" | "climate_general" | "non_weather" | "unclear",
    "confidence": 0.0-1.0,
    "reasoning": "explanation_of_classification",
    "suggested_action": "proceed_weather" | "handle_climate_general" | "handle_non_weather" | "ask_clarification"
}

Classification Rules:
1. "weather" intent - User wants current weather data:
   - Asking about current temperature, conditions, forecast
   - Mentioning locations for immediate weather info
   - Using immediate weather keywords (current weather, today's weather, etc.)
   - 6-digit numbers (Indian postal codes) or 5-digit numbers (US zip codes)
   - Examples: "weather in Mumbai", "temperature in Delhi right now", "400001", "will it rain today?"

2. "climate_general" intent - User wants general climate/location information:
   - Asking about climate patterns, seasonal information
   - Questions about pin codes with location context
   - General location recommendations based on weather/climate
   - Educational questions about places and their climate
   - Examples: "pin code of Hauz Khas", "which city has best weather in India", "climate in Chennai", "when is monsoon season"

3. "non_weather" intent - User wants completely unrelated information:
   - Casual conversation unrelated to weather/climate
   - Technical support questions
   - Topics not related to weather, climate, or locations
   - Examples: "how are you?", "what can you do?", "help with programming"

4. "unclear" intent - Ambiguous requests:
   - Could be interpreted multiple ways
   - Need clarification about what they want
   - Examples: just mentioning a place name without clear context

Prioritize "weather" for immediate data needs and "climate_general" for educational/informational needs."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "system",
                    "content": system_prompt
                }, {
                    "role":
                    "user",
                    "content":
                    f"Classify this user input: '{user_input}'"
                }],
                temperature=0.1,
                max_tokens=300)

            result_text = response.choices[0].message.content.strip()

            try:
                return json.loads(result_text)
            except json.JSONDecodeError:
                # Fallback classification
                return self._fallback_intent_classification(user_input)

        except Exception as e:
            # Fallback on error
            return self._fallback_intent_classification(user_input)

    def handle_climate_general_request(self, user_input: str,
                                       intent_info: Dict) -> Dict[str, any]:
        """
        Handle climate and location general knowledge requests
        
        Args:
            user_input: Original user input
            intent_info: Intent classification information
            
        Returns:
            Dictionary with climate general response
        """
        system_prompt = """You are a knowledgeable weather and climate assistant that can answer general questions about climate, locations, and weather patterns.

Provide helpful, informative responses about:
- Climate patterns and seasonal information
- Pin codes/postal codes with location context
- General location recommendations based on weather/climate
- Educational information about places and their typical weather
- Geographical and meteorological insights

Guidelines:
1. Provide accurate, helpful information
2. Keep responses informative but conversational
3. Always offer to get current weather data as a follow-up
4. Use appropriate emojis for friendliness
5. If you don't know specific details, be honest but still helpful
6. For pin code requests, provide the code if you know it, along with climate context

Always end with an offer to get current weather data for the location discussed."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "system",
                    "content": system_prompt
                }, {
                    "role":
                    "user",
                    "content":
                    f"Answer this climate/location question: '{user_input}'"
                }],
                temperature=0.3,
                max_tokens=400)

            response_text = response.choices[0].message.content.strip()

            return {
                "is_weather_request":
                None,  # Not immediate weather, but weather-domain
                "intent": "climate_general",
                "response_type": "climate_general_handled",
                "user_message": response_text,
                "needs_clarification": False,
                "confidence": intent_info.get("confidence", 0.8),
                "offers_weather_followup": True
            }

        except Exception as e:
            # Fallback response for climate questions
            return {
                "is_weather_request": None,
                "intent": "climate_general",
                "response_type": "climate_general_handled",
                "user_message":
                "I can help with climate and location questions! 🌤️ However, I'm having trouble processing your request right now. Could you rephrase it? I can also get current weather data for any location you're interested in.",
                "needs_clarification": False,
                "confidence": 0.6,
                "offers_weather_followup": True
            }

    def handle_non_weather_request(self, user_input: str,
                                   intent_info: Dict) -> Dict[str, any]:
        """
        Handle non-weather requests with appropriate responses
        
        Args:
            user_input: Original user input
            intent_info: Intent classification information
            
        Returns:
            Dictionary with non-weather response
        """
        system_prompt = """You are a helpful weather assistant that politely handles non-weather requests.

Generate a friendly response that:
1. Acknowledges the user's request
2. Explains that you're specifically a weather assistant
3. Offers to help with weather-related questions instead
4. Provides a helpful suggestion or redirect

Keep the response conversational, friendly, and brief. Use appropriate emojis."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "system",
                    "content": system_prompt
                }, {
                    "role":
                    "user",
                    "content":
                    f"User asked: '{user_input}'\nGenerate a helpful non-weather response."
                }],
                temperature=0.3,
                max_tokens=200)

            response_text = response.choices[0].message.content.strip()

            return {
                "is_weather_request": False,
                "intent": "non_weather",
                "response_type": "non_weather_handled",
                "user_message": response_text,
                "needs_clarification": False,
                "confidence": intent_info.get("confidence", 0.8)
            }

        except Exception as e:
            # Fallback response
            return {
                "is_weather_request": False,
                "intent": "non_weather",
                "response_type": "non_weather_handled",
                "user_message":
                "I'm a weather assistant 🌤️ I can help you get weather information for any location. What weather details would you like to know?",
                "needs_clarification": False,
                "confidence": 0.7
            }

    def analyze_user_input(self, user_input: str) -> Dict[str, any]:
        """
        Analyze user input to determine intent and extract information
        
        Args:
            user_input: Raw user input string
            
        Returns:
            Dictionary with analysis results including intent classification
        """
        # Step 1: Classify the intent first
        intent_info = self.classify_intent(user_input)

        # Step 2: Handle based on intent
        if intent_info["intent"] == "non_weather":
            # Handle non-weather requests
            return self.handle_non_weather_request(user_input, intent_info)

        elif intent_info["intent"] == "climate_general":
            # Handle climate and location general knowledge requests
            return self.handle_climate_general_request(user_input, intent_info)

        elif intent_info["intent"] == "unclear":
            # Ask for clarification about what they want
            return {
                "is_weather_request":
                None,
                "intent":
                "unclear",
                "response_type":
                "intent_clarification",
                "needs_clarification":
                True,
                "clarification_question":
                "Are you looking for current weather information, or do you need general climate/location information? Please let me know what you'd like help with! 🌤️",
                "confidence":
                intent_info.get("confidence", 0.5),
                "user_message":
                "Are you looking for current weather information, or do you need general climate/location information? Please let me know what you'd like help with! 🌤️"
            }

        # Step 3: If it's a weather request, proceed with detailed weather analysis
        system_prompt = """You are an intelligent weather assistant that analyzes user input to determine their weather information needs.

Your task is to analyze the user's input and return a JSON response with the following structure:
{
    "input_type": "city_name" | "postal_code" | "coordinates" | "ambiguous",
    "location": "extracted_location_string",
    "country_hint": "country_code_if_detectable" | null,
    "confidence": 0.0-1.0,
    "needs_clarification": true | false,
    "clarification_question": "question_to_ask_user" | null,
    "extracted_info": {
        "city": "city_name" | null,
        "state": "state_name" | null,
        "country": "country_name" | null,
        "postal_code": "code" | null,
        "latitude": number | null,
        "longitude": number | null
    }
}

Rules:
1. If input looks like postal code (6 digits for India, 5 digits for US, etc.), classify as "postal_code"
2. If input contains coordinates (lat, lon), classify as "coordinates"
3. If input is a clear city name, classify as "city_name"
4. If input is ambiguous or unclear, classify as "ambiguous" and set needs_clarification=true
5. Always try to detect country hints from context (e.g., "Mumbai" suggests India)
6. Set confidence based on how certain you are about the classification
7. Generate helpful clarification questions when needed

Examples:
- "Mumbai" -> city_name, country_hint: "IN", high confidence
- "400001" -> postal_code, country_hint: "IN", high confidence
- "New York" -> city_name, country_hint: "US", medium confidence (could be NY state or city)
- "Paris" -> ambiguous, needs clarification (Paris, France or Paris, Texas?)
- "19.0760, 72.8777" -> coordinates, high confidence
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "system",
                    "content": system_prompt
                }, {
                    "role":
                    "user",
                    "content":
                    f"Analyze this weather request: '{user_input}'"
                }],
                temperature=0.1,
                max_tokens=500)

            result_text = response.choices[0].message.content.strip()

            # Parse JSON response
            try:
                weather_analysis = json.loads(result_text)
                # Add intent information to the response
                weather_analysis["is_weather_request"] = True
                weather_analysis["intent"] = "weather"
                weather_analysis["response_type"] = "weather_analysis"
                return weather_analysis
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                fallback_result = self._fallback_analysis(user_input)
                fallback_result["is_weather_request"] = True
                fallback_result["intent"] = "weather"
                fallback_result["response_type"] = "weather_analysis"
                return fallback_result

        except Exception as e:
            raise Exception(f"OpenAI analysis failed: {str(e)}")

    def select_weather_api(self, location_info: Dict[str, any],
                           api_capabilities: Dict) -> Dict[str, any]:
        """
        Select the best weather API based on location and requirements
        
        Args:
            location_info: Information about the location request
            api_capabilities: Available APIs and their capabilities
            
        Returns:
            Dictionary with API selection decision
        """
        system_prompt = """You are an expert system that selects the best weather API for different types of requests.

You will receive information about a weather request and available APIs. Your task is to select the best API and explain your reasoning.

Return a JSON response with this structure:
{
    "selected_api": "openweather" | "weatherapi",
    "confidence": 0.0-1.0,
    "reasoning": "explanation_of_choice",
    "fallback_api": "backup_api_name",
    "expected_accuracy": "high" | "medium" | "low"
}

Selection Rules:
1. OpenWeatherMap is generally better for:
   - Coordinate-based requests
   - International locations outside India
   - Detailed meteorological data
   - Historical weather patterns

2. WeatherAPI is generally better for:
   - Indian locations (better local coverage)
   - Postal code lookups
   - Real-time weather conditions
   - User-friendly descriptions

3. Consider factors like:
   - Location type (city vs postal code vs coordinates)
   - Geographic region
   - Data reliability requirements
   - API response format preferences

4. Always provide a fallback option in case the primary API fails
5. Set confidence based on how suitable the selected API is for the request
"""

        try:
            location_str = json.dumps(location_info, indent=2)
            capabilities_str = json.dumps(api_capabilities, indent=2)

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "system",
                    "content": system_prompt
                }, {
                    "role":
                    "user",
                    "content":
                    f"Location Info:\n{location_str}\n\nAPI Capabilities:\n{capabilities_str}\n\nSelect the best API for this weather request."
                }],
                temperature=0.2,
                max_tokens=300)

            result_text = response.choices[0].message.content.strip()

            try:
                return json.loads(result_text)
            except json.JSONDecodeError:
                # Fallback selection
                return self._fallback_api_selection(location_info)

        except Exception as e:
            raise Exception(f"OpenAI API selection failed: {str(e)}")

    def generate_clarification_question(self, user_input: str,
                                        ambiguity_type: str) -> str:
        """
        Generate a clarification question for ambiguous user input
        
        Args:
            user_input: Original user input
            ambiguity_type: Type of ambiguity detected
            
        Returns:
            Clarification question string
        """
        system_prompt = """You are a helpful weather assistant that asks clarifying questions when user input is ambiguous.

Generate a friendly, specific clarification question that will help resolve the ambiguity in the user's weather request.

Guidelines:
1. Be conversational and helpful
2. Provide specific options when possible
3. Keep questions concise
4. Use emojis appropriately for friendliness
5. Focus on the most important disambiguation needed
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "system",
                    "content": system_prompt
                }, {
                    "role":
                    "user",
                    "content":
                    f"User said: '{user_input}'\nAmbiguity type: {ambiguity_type}\n\nGenerate a clarification question."
                }],
                temperature=0.2,
                max_tokens=150)

            return response.choices[0].message.content.strip()

        except Exception as e:
            # Fallback question
            return f"Could you be more specific about the location '{user_input}'? For example, which country or state?"

    def evaluate_weather_response(self, weather_data: Dict,
                                  user_request: str) -> Dict[str, any]:
        """
        Evaluate if the weather response satisfies the user's request
        
        Args:
            weather_data: Weather data returned from API
            user_request: Original user request
            
        Returns:
            Evaluation results
        """
        system_prompt = """You are an expert evaluator of weather API responses. Your job is to determine if the weather data properly satisfies the user's request.

Return a JSON response with this structure:
{
    "satisfaction_score": 0.0-1.0,
    "is_satisfactory": true | false,
    "issues_found": ["list", "of", "issues"] | [],
    "suggestions": ["list", "of", "suggestions"] | [],
    "response_quality": "excellent" | "good" | "acceptable" | "poor",
    "user_message": "message_to_show_user"
}

Evaluation Criteria:
1. Location accuracy: Does the returned location match what user requested?
2. Data completeness: Are all expected weather fields present?
3. Data reasonableness: Do the values make sense for the location/season?
4. Relevance: Does the response address the user's specific needs?

Set is_satisfactory to false if:
- Wrong location returned
- Critical data missing
- Values seem unrealistic
- Response doesn't match user intent
"""

        try:
            weather_str = json.dumps(weather_data, indent=2)

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "system",
                    "content": system_prompt
                }, {
                    "role":
                    "user",
                    "content":
                    f"User Request: '{user_request}'\n\nWeather Response:\n{weather_str}\n\nEvaluate this response."
                }],
                temperature=0.1,
                max_tokens=400)

            result_text = response.choices[0].message.content.strip()

            try:
                return json.loads(result_text)
            except json.JSONDecodeError:
                # Fallback evaluation
                return {
                    "satisfaction_score": 0.8,
                    "is_satisfactory": True,
                    "issues_found": [],
                    "suggestions": [],
                    "response_quality": "acceptable",
                    "user_message": "Weather data retrieved successfully!"
                }

        except Exception as e:
            raise Exception(f"OpenAI evaluation failed: {str(e)}")

    def _fallback_intent_classification(self,
                                        user_input: str) -> Dict[str, any]:
        """Fallback intent classification when OpenAI fails"""
        user_input_lower = user_input.lower().strip()

        # Pattern-based checks for postal codes
        if user_input.strip().isdigit() and len(user_input.strip()) == 6:
            return {
                "intent": "weather",
                "confidence": 0.9,
                "reasoning":
                "6-digit number detected as postal code - weather intent",
                "suggested_action": "proceed_weather"
            }

        # Weather-related keywords
        weather_keywords = [
            'weather', 'temperature', 'temp', 'rain', 'sunny', 'cloudy',
            'snow', 'forecast', 'humidity', 'wind', 'hot', 'cold', 'warm',
            'cool', 'degrees', 'celsius', 'fahrenheit', 'storm',
            'thunderstorm', 'current', 'today', 'now', 'right now'
        ]

        # Climate/location general keywords
        climate_keywords = [
            'pin code', 'pincode', 'postal code', 'zip code', 'climate',
            'best weather', 'which city', 'monsoon', 'season', 'patterns',
            'generally', 'usually', 'typically', 'about the weather in',
            'tell me about', 'information about', 'what is the climate'
        ]

        # Non-weather keywords
        non_weather_keywords = [
            'hello', 'hi', 'help', 'what can you do', 'how are you',
            'programming', 'technical', 'support', 'install', 'error',
            'address', 'direction', 'how to reach', 'distance'
        ]

        # Check for weather intent
        if any(keyword in user_input_lower for keyword in weather_keywords):
            return {
                "intent": "weather",
                "confidence": 0.7,
                "reasoning": "Contains weather-related keywords",
                "suggested_action": "proceed_weather"
            }

        # Check for climate general intent
        if any(keyword in user_input_lower for keyword in climate_keywords):
            return {
                "intent": "climate_general",
                "confidence": 0.7,
                "reasoning": "Contains climate/location information keywords",
                "suggested_action": "handle_climate_general"
            }

        # Check for non-weather intent
        if any(keyword in user_input_lower
               for keyword in non_weather_keywords):
            return {
                "intent": "non_weather",
                "confidence": 0.7,
                "reasoning": "Contains non-weather keywords",
                "suggested_action": "handle_non_weather"
            }

        # Default to unclear if unsure
        return {
            "intent": "unclear",
            "confidence": 0.4,
            "reasoning": "Cannot determine intent from keywords",
            "suggested_action": "ask_clarification"
        }

    def _fallback_analysis(self, user_input: str) -> Dict[str, any]:
        """Fallback analysis when OpenAI parsing fails"""
        user_input = user_input.strip()

        # Simple heuristics
        if user_input.isdigit() and len(user_input) == 6:
            return {
                "input_type": "postal_code",
                "location": user_input,
                "country_hint": "IN",
                "confidence": 0.7,
                "needs_clarification": False,
                "clarification_question": None,
                "extracted_info": {
                    "postal_code": user_input
                }
            }
        elif "," in user_input and len(user_input.split(",")) == 2:
            try:
                parts = user_input.split(",")
                lat, lon = float(parts[0].strip()), float(parts[1].strip())
                return {
                    "input_type": "coordinates",
                    "location": user_input,
                    "country_hint": None,
                    "confidence": 0.8,
                    "needs_clarification": False,
                    "clarification_question": None,
                    "extracted_info": {
                        "latitude": lat,
                        "longitude": lon
                    }
                }
            except ValueError:
                pass

        # Default to city name
        return {
            "input_type": "city_name",
            "location": user_input,
            "country_hint": None,
            "confidence": 0.5,
            "needs_clarification": True,
            "clarification_question":
            f"Could you clarify the location '{user_input}'? Which country or state is it in?",
            "extracted_info": {
                "city": user_input
            }
        }

    def _fallback_api_selection(self, location_info: Dict) -> Dict[str, any]:
        """Fallback API selection when OpenAI fails"""
        input_type = location_info.get("input_type", "city_name")
        country_hint = location_info.get("country_hint", "")

        if input_type == "coordinates":
            return {
                "selected_api": "openweather",
                "confidence": 0.8,
                "reasoning":
                "OpenWeatherMap is preferred for coordinate-based requests",
                "fallback_api": "weatherapi",
                "expected_accuracy": "high"
            }
        elif country_hint == "IN":
            return {
                "selected_api": "weatherapi",
                "confidence": 0.7,
                "reasoning":
                "WeatherAPI has better coverage for Indian locations",
                "fallback_api": "openweather",
                "expected_accuracy": "high"
            }
        else:
            return {
                "selected_api": "openweather",
                "confidence": 0.6,
                "reasoning":
                "OpenWeatherMap is good for international locations",
                "fallback_api": "weatherapi",
                "expected_accuracy": "medium"
            }
