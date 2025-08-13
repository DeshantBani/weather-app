"""
AI-powered weather application with OpenAI integration
"""
import os
from dotenv import load_dotenv
from weather_app.services.weather_service import AIWeatherService
from weather_app.utils.validators import InputValidator


def main():
    """Main application function with AI-powered conversation"""

    # Load environment variables
    load_dotenv()

    # Initialize AI weather service
    try:
        weather_service = AIWeatherService(
            openweather_key=os.getenv('OPENWEATHER_API_KEY'),
            weatherapi_key=os.getenv('WEATHERAPI_KEY'),
            openai_key=os.getenv('OPENAI_API_KEY'))
        print("🤖 AI-Powered Weather Assistant")
        print("=" * 50)
        print(
            "Welcome! I'm your intelligent weather assistant powered by GPT-4o mini."
        )
        print(
            "I can understand natural language requests and choose the best API for you."
        )
        print("")
        print("You can ask me about weather in various ways:")
        print("• 'What's the weather in Mumbai?' (current weather)")
        print("• 'Weather for postal code 400001' (postal codes)")
        print("• 'Temperature in New York' (specific data)")
        print("• 'What's the climate like in Chennai?' (general climate)")
        print("• 'Pin code of Hauz Khas Delhi' (location info)")
        print("• 'Which city has best weather in India?' (recommendations)")
        print("")
        print("Special commands:")
        print("• Type 'stats' to see API usage statistics")
        print("• Type 'quit' to exit")
        print("=" * 50)

    except ValueError as e:
        print(f"❌ Error initializing AI weather service: {e}")
        print(
            "Please check your .env file and ensure you have the required API keys:"
        )
        print("- At least one weather API key (OpenWeatherMap or WeatherAPI)")
        print("- OpenAI API key for intelligent processing")
        return

    session_id = "main_session"

    while True:
        try:
            # Check if we're waiting for clarification
            conversation_status = weather_service.get_conversation_status(
                session_id)

            if conversation_status.get('waiting_for_clarification', False):
                user_input = input("\n🤔 Please clarify: ").strip()
                if not user_input:
                    print("⚠️  Please provide a response to continue.")
                    continue

                if user_input.lower() == 'quit':
                    weather_service.clear_conversation(session_id)
                    print("👋 Goodbye!")
                    break

                # Handle clarification response
                result = weather_service.handle_clarification_response(
                    user_input, session_id)
            else:
                # Get new weather request
                user_input = input("\n🌍 Ask me about the weather: ").strip()

                if not user_input:
                    print("⚠️  Please enter a weather request.")
                    continue

                if user_input.lower() == 'quit':
                    print("👋 Goodbye!")
                    break

                if user_input.lower() == 'stats':
                    stats = weather_service.get_api_usage_stats()
                    print("\n📊 AI Weather Assistant Statistics:")
                    print(
                        f"OpenWeatherMap requests: {stats.get('openweather', 0)}"
                    )
                    print(f"WeatherAPI requests: {stats.get('weatherapi', 0)}")
                    print(f"Total requests: {stats.get('total', 0)}")
                    print(
                        f"AI decisions made: {stats.get('ai_decisions_made', 0)}"
                    )

                    # Show API performance if available
                    if 'openweather_avg_satisfaction' in stats:
                        print(
                            f"OpenWeatherMap avg satisfaction: {stats['openweather_avg_satisfaction']:.2f}"
                        )
                    if 'weatherapi_avg_satisfaction' in stats:
                        print(
                            f"WeatherAPI avg satisfaction: {stats['weatherapi_avg_satisfaction']:.2f}"
                        )
                    continue

                print(f"\n🤔 Analyzing your request: '{user_input}'...")

                # Process weather request with AI
                result = weather_service.process_weather_request(
                    user_input, session_id)

            # Handle different response types
            if result['status'] == 'non_weather_handled':
                print(f"\n💬 {result['message']}")

            elif result['status'] == 'climate_general_handled':
                print(f"\n🌍 {result['message']}")
                if result.get('offers_weather_followup', False):
                    print(
                        "💡 Would you like current weather data for any location mentioned above?"
                    )

            elif result['status'] == 'needs_clarification':
                print(f"\n❓ {result['message']}")
                print(
                    "💡 Please provide more details so I can help you better.")

            elif result['status'] == 'success':
                weather_data = result['weather_data']
                api_used = result['api_used']
                confidence = result['confidence']
                reasoning = result['reasoning']
                evaluation = result.get('evaluation', {})

                print(f"\n✅ {result['message']}")
                print(
                    f"🧠 AI selected: {api_used.upper()} (confidence: {confidence:.1%})"
                )
                if reasoning:
                    print(f"💭 Reasoning: {reasoning}")

                print("\n" + "=" * 60)
                print(weather_data)
                print("=" * 60)

                # Show evaluation feedback if available
                response_quality = evaluation.get('response_quality', '')
                if response_quality and response_quality != 'acceptable':
                    print(f"\n📈 Response Quality: {response_quality.title()}")

                suggestions = evaluation.get('suggestions', [])
                if suggestions:
                    print("💡 AI Suggestions:")
                    for suggestion in suggestions[:
                                                  2]:  # Limit to 2 suggestions
                        print(f"   • {suggestion}")

            elif result['status'] == 'error':
                print(f"\n❌ {result['message']}")
                error_details = result.get('error_details', '')
                if error_details and 'API' in error_details:
                    print(
                        "💡 This might be a temporary API issue. Please try again."
                    )

        except KeyboardInterrupt:
            weather_service.clear_conversation(session_id)
            print("\n\n👋 Interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
            print(
                "💡 Please try again or contact support if the issue persists.")
            weather_service.clear_conversation(session_id)


def demo_with_ai_analysis():
    """Demo function showcasing AI analysis capabilities"""

    # Load environment variables
    load_dotenv()

    try:
        weather_service = AIWeatherService(
            openweather_key=os.getenv('OPENWEATHER_API_KEY'),
            weatherapi_key=os.getenv('WEATHERAPI_KEY'),
            openai_key=os.getenv('OPENAI_API_KEY'))

        print("🤖 AI Weather Assistant Demo")
        print("=" * 50)
        print(
            "Showcasing AI-powered weather request analysis and API selection")
        print()

        # Test various input types to demonstrate AI capabilities
        test_requests = [
            "What's the weather like in Mumbai?",
            "400001",  # Mumbai postal code
            "Temperature in Delhi today",
            "110001",  # Delhi postal code
            "Weather for Bangalore",
            "How's the weather in New York?",
            "Paris weather",  # Ambiguous - could be France or Texas
            "19.0760, 72.8777",  # Coordinates for Mumbai
            "Climate in Chennai",
            "Is it raining in London?"
        ]

        for i, request in enumerate(test_requests, 1):
            try:
                print(f"\n🔍 Test {i}: '{request}'")
                print("-" * 40)

                result = weather_service.process_weather_request(
                    request, f"demo_session_{i}")

                if result['status'] == 'needs_clarification':
                    print(f"❓ AI needs clarification: {result['message']}")
                    print(f"   Confidence: {result.get('confidence', 0):.1%}")

                elif result['status'] == 'success':
                    weather_data = result['weather_data']
                    print(f"✅ Success! API used: {result['api_used'].upper()}")
                    print(
                        f"   Location: {weather_data.city}, {weather_data.country}"
                    )
                    print(f"   Temperature: {weather_data.temperature}°C")
                    print(f"   AI Confidence: {result['confidence']:.1%}")
                    print(f"   Reasoning: {result['reasoning']}")

                    # Show evaluation
                    evaluation = result.get('evaluation', {})
                    quality = evaluation.get('response_quality', 'unknown')
                    satisfaction = evaluation.get('satisfaction_score', 0)
                    print(
                        f"   Response Quality: {quality.title()} (score: {satisfaction:.2f})"
                    )

                elif result['status'] == 'error':
                    print(f"❌ Error: {result['message']}")

            except Exception as e:
                print(f"❌ Failed: {e}")

        # Show comprehensive statistics
        print("\n" + "=" * 50)
        print("📊 Final AI Statistics:")
        stats = weather_service.get_api_usage_stats()
        for key, value in stats.items():
            if isinstance(value, float):
                print(f"{key}: {value:.3f}")
            else:
                print(f"{key}: {value}")

    except Exception as e:
        print(f"❌ Demo failed: {e}")
        print(
            "Please ensure you have all required API keys in your .env file.")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        demo_with_ai_analysis()
    else:
        main()
