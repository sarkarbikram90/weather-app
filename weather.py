"""
Weather API Client - Synchronous Version for Streamlit
Fetches weather data from OpenWeatherMap API
"""
import requests
import os
from dotenv import load_dotenv

load_dotenv()

# Get API key from environment
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "demo_key")
WEATHER_API_URL = "https://api.openweathermap.org/data/2.5/weather"

def fetch_weather_data(city: str, country_code: str = "US"):
    """
    Fetch weather from OpenWeatherMap API (synchronous)
    
    Args:
        city: City name
        country_code: ISO country code (e.g., US, UK, IN)
    
    Returns:
        dict: Normalized weather data
    
    Raises:
        Exception: If API call fails
    """
    params = {
        "q": f"{city},{country_code}",
        "appid": WEATHER_API_KEY,
        "units": "metric"  # Celsius
    }
    
    try:
        response = requests.get(WEATHER_API_URL, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        # Transform API response to our standard format
        return {
            "city": data["name"],
            "temperature": data["main"]["temp"],
            "description": data["weather"][0]["description"],
            "humidity": data["main"]["humidity"],
            "wind_speed": data["wind"]["speed"]
        }
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            raise Exception(f"City '{city}' not found")
        elif e.response.status_code == 401:
            raise Exception("Invalid API key - please set WEATHER_API_KEY in .env")
        else:
            raise Exception(f"Weather API error: {e}")
    
    except requests.exceptions.Timeout:
        raise Exception("Weather API timeout - please try again")
    
    except Exception as e:
        raise Exception(f"Failed to fetch weather: {str(e)}")
