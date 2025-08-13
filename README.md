# 🌤️ AI-Powered Weather Assistant

An intelligent weather chatbot that uses OpenAI GPT-4o mini to provide weather information, climate insights, and location-based guidance through natural language conversations.

## 🚀 Features

### 🤖 AI-Powered Intelligence

- **Smart Intent Recognition**: Distinguishes between weather requests, climate questions, and general inquiries
- **Intelligent API Selection**: Automatically chooses the best weather API based on location and request type
- **Natural Language Processing**: Understands various input formats (city names, postal codes, coordinates)
- **Conversation Management**: Maintains context across multi-turn conversations

### 🌍 Multi-API Weather Integration

- **OpenWeatherMap API**: Excellent for international locations and coordinate-based requests
- **WeatherAPI**: Optimized for Indian locations and postal code lookups
- **Automatic Fallbacks**: Seamlessly switches between APIs if one fails

### 📍 Location Intelligence

- **Postal Code Recognition**: Automatically detects and processes 6-digit Indian postal codes
- **Coordinate Support**: Accepts latitude/longitude coordinates
- **Smart Location Parsing**: Extracts locations from natural language input
- **Indian Postal Service Integration**: Converts postal codes to city names

### 💬 Enhanced Conversational Experience

- **Climate Knowledge**: Answers general climate and geography questions
- **Weather Recommendations**: Provides insights about best weather locations
- **Clarification Handling**: Asks intelligent follow-up questions when needed
- **Multi-format Support**: Handles casual conversation and specific weather queries

## 🛠️ Technology Stack

- **Python 3.8+**
- **OpenAI GPT-4o mini**: Core AI intelligence
- **FastAPI/Flask Ready**: Modular design for web integration
- **Multiple Weather APIs**: OpenWeatherMap, WeatherAPI
- **Comprehensive Testing**: pytest with mock support

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- Virtual environment (recommended)
- API keys for OpenAI and weather services

### Setup

1. **Clone the repository**

```bash
git clone <repository-url>
cd CaRPM_Chatbot
```

2. **Create and activate virtual environment**

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

```bash
cp .env.example .env
# Edit .env file with your API keys
```

### Required API Keys

Create a `.env` file with the following:

```env
# Required: OpenAI API Key for AI functionality
OPENAI_API_KEY=sk-proj-your-openai-api-key-here

# Required: At least one weather API key
OPENWEATHER_API_KEY=your-openweather-api-key-here
WEATHERAPI_KEY=your-weatherapi-key-here
```

### 🔒 Security Notes

- **Never commit your `.env` file**: It contains sensitive API keys
- **Use the provided `.env.example`**: Copy it to `.env` and add your keys
- **Keep API keys secure**: Don't share them or include them in screenshots
- **Repository is secure**: All API keys are properly loaded from environment variables

#### How to Get API Keys

- **OpenAI**: Visit [OpenAI Platform](https://platform.openai.com/api-keys)
- **OpenWeatherMap**: Sign up at [OpenWeatherMap](https://openweathermap.org/api)
- **WeatherAPI**: Register at [WeatherAPI](https://www.weatherapi.com/)

## 🚀 Usage

### Interactive Mode

```bash
python main.py
```

### Demo Mode

```bash
python main.py demo
```

### Running Tests

```bash
# Run all tests
python run.py test

# Or using pytest directly
pytest tests/ -v
```

## 🌟 Example Interactions

### Weather Requests

```
You: What's the weather in Mumbai?
Assistant: ✅ Current weather for Mumbai: 28°C, partly cloudy
🧠 AI selected: WEATHERAPI (confidence: 85.0%)

You: 400001
Assistant: ✅ Weather for Mumbai (postal code 400001): 28°C, light rain
🧠 AI selected: WEATHERAPI (confidence: 90.0%)

You: 19.0760, 72.8777
Assistant: ✅ Weather for coordinates (19.08°N, 72.88°E): 29°C, clear sky
🧠 AI selected: OPENWEATHER (confidence: 95.0%)
```

### Climate & Location Questions

```
You: What's the pin code of Hauz Khas?
Assistant: 🌍 Hauz Khas, Delhi has pin code 110016. The area typically experiences...
💡 Would you like current weather data for Hauz Khas?

You: Which city in India has the best weather?
Assistant: 🌍 Cities like Bangalore, Pune, and Kochi are known for pleasant weather...
💡 Would you like current weather data for any of these cities?

You: When does monsoon start in Mumbai?
Assistant: 🌍 Monsoon typically arrives in Mumbai around early June...
💡 Would you like to check current weather conditions in Mumbai?
```

### Problem Resolution

```
You: My AC doesn't work
Assistant: ❓ I can help with weather information that might be relevant...
Could you tell me your location so I can check current temperature conditions?
```

## 🏗️ Project Structure

```
CaRPM_Chatbot/
├── main.py                     # Main application entry point
├── run.py                      # Test runner and demo launcher
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── weather_app/               # Main application package
│   ├── api/                   # External API integrations
│   │   ├── openweather.py     # OpenWeatherMap API client
│   │   ├── weatherapi.py      # WeatherAPI client
│   │   └── postal_service.py  # Postal code lookup service
│   ├── models/                # Data models
│   │   └── weather.py         # WeatherData and LocationData models
│   ├── services/              # Business logic services
│   │   ├── openai_service.py  # OpenAI GPT-4o mini integration
│   │   ├── api_selector.py    # AI-powered API selection
│   │   └── weather_service.py # Main orchestration service
│   └── utils/                 # Utility functions
│       └── validators.py      # Input validation utilities
└── tests/                     # Comprehensive unit tests
    ├── test_openai_service.py
    ├── test_openweather_api.py
    └── test_weatherapi_client.py
```

## 🔧 Configuration

### Supported Weather APIs

| API                | Best For                             | Features                                   |
| ------------------ | ------------------------------------ | ------------------------------------------ |
| **WeatherAPI**     | Indian locations, postal codes       | Better local coverage, postal code support |
| **OpenWeatherMap** | International locations, coordinates | Global coverage, precise coordinates       |

### AI Decision Factors

The AI considers multiple factors when selecting APIs:

- **Location type**: City name vs postal code vs coordinates
- **Geographic region**: Indian locations favor WeatherAPI
- **API capabilities**: Specific strengths of each service
- **Performance history**: Success rates and response quality
- **Load balancing**: Distributes requests across APIs

## 🧪 Testing

### Test Coverage

- **Unit Tests**: All major components tested with mocks
- **Integration Tests**: API interactions and error handling
- **AI Service Tests**: OpenAI integration and fallback scenarios
- **End-to-End Tests**: Complete conversation flows

### Running Specific Tests

```bash
# Test OpenAI integration
pytest tests/test_openai_service.py -v

# Test weather APIs
pytest tests/test_openweather_api.py tests/test_weatherapi_client.py -v

# Test with coverage
pytest --cov=weather_app tests/
```

## 📊 Performance Monitoring

### Statistics Tracking

```bash
# View usage statistics
You: stats
📊 AI Weather Assistant Statistics:
OpenWeatherMap requests: 15
WeatherAPI requests: 23
Total requests: 38
AI decisions made: 35
```

### API Performance Metrics

- Response times and success rates
- User satisfaction scores
- API selection accuracy
- Error handling effectiveness

## 🚨 Error Handling

### Robust Fallback System

1. **Primary API fails** → Automatically tries secondary API
2. **OpenAI unavailable** → Falls back to rule-based logic
3. **Postal code lookup fails** → Uses city name search
4. **Network issues** → Graceful error messages with retry suggestions

### Common Issues & Solutions

| Issue                                    | Cause                      | Solution                               |
| ---------------------------------------- | -------------------------- | -------------------------------------- |
| `ValueError: OpenAI API key is required` | Missing/invalid OpenAI key | Check `.env` file and API key validity |
| `City 'XYZ' not found`                   | Invalid location           | Try postal code or coordinates         |
| `Rate limit exceeded`                    | Too many API calls         | Wait or upgrade API plan               |
| `Connection timeout`                     | Network issues             | Check internet connection              |

## 🔮 Future Enhancements

### Planned Features

- **Image Weather Reports**: Upload photos for location-based weather
- **Weather Alerts**: Proactive notifications for severe weather
- **Historical Weather**: Access to past weather data and trends
- **Weather Recommendations**: Activity suggestions based on conditions

### Architecture Roadmap

- **MCP Integration**: Model Context Protocol for dynamic API management
- **Multi-language Support**: Conversations in multiple languages
- **Voice Interface**: Speech-to-text and text-to-speech capabilities
- **Web Dashboard**: Real-time analytics and monitoring interface

## 👥 Contributing

### Development Setup

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make changes and add tests
4. Run test suite: `pytest tests/ -v`
5. Submit a pull request

### Code Standards

- Follow PEP 8 style guidelines
- Add docstrings to all functions
- Include unit tests for new features
- Update README for significant changes

---
