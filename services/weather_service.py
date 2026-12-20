import requests
import time
import logging
import config
from typing import Dict, Any, Optional
logger = logging.getLogger("Weather_Logger")

class WeatherService:
    def __init__(self):
        self.lat = config.LAT
        self.lon = config.LON
        self.url = f"https://api.open-meteo.com/v1/forecast?latitude={self.lat}&longitude={self.lon}&current_weather=true"
        self.last_fetch = 0
        self.cache_duration = 1800
        self.cached_weather = None
        self.weathercodes = {
            0: {"text": "Sonnig", "icon": "☀️"},
            1: {"text": "Überwiegend klar", "icon": "🌤️"},
            2: {"text": "Teilweise bewölkt", "icon": "⛅"},
            3: {"text": "Bedeckt", "icon": "☁️"},
            45: {"text": "Nebel", "icon": "🌫️"},
            48: {"text": "Raufrost-Nebel", "icon": "🌫️"},
            51: {"text": "Leichter Sprühregen", "icon": "🌧️"},
            61: {"text": "Leichter Regen", "icon": "🌧️"},
            63: {"text": "Regen", "icon": "🌧️"},
            65: {"text": "Starker Regen", "icon": "🌧️"},
            71: {"text": "Leichter Schneefall", "icon": "❄️"},
            75: {"text": "Starker Schneefall", "icon": "❄️"},
            95: {"text": "Gewitter", "icon": "🌩️"}
        }
    def get_current_weather(self) -> dict:
        now = time.time()

        if self.cached_weather and (now - self.last_fetch < self.cache_duration):
            return self.cached_weather

        try:
            response = requests.get(self.url,timeout=10)
            logger.info("Lese Link ein")
            if response.status_code == 200:
                logger.info("Einlesen erfolgreich")

                data = response.json().get("current_weather", {})

                temp = data.get("temperature", 0.0)
                code = data.get("weathercode", 0)
                wind = data.get("windspeed", 0.0)

                weather_info = self.weathercodes.get(code, {"text": "Unbekannt", "icon": "❓"})

                self.cached_weather = {
                    "temp": temp,
                    "wind": wind,
                    "code": code,
                    "text": weather_info["text"],
                    "icon": weather_info["icon"]
                }
                self.last_fetch = now
                return self.cached_weather
        except Exception as e:
            logger.error(f"Fehler beim Abrufen der Wetterdaten: {e}")

        return self.cached_weather or {}
