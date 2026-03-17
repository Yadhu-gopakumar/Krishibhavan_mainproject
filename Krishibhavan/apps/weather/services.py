
import os
import requests
import numpy as np
from datetime import datetime
from django.conf import settings
from .models import WeatherHistory
from django.utils.translation import gettext_lazy as _
from django.core.cache import cache

# --- Constants & Config ---
API_KEY = "14e359998245563168f1dd4567bc06b7"
LAT = 9.5600
LON = 76.6020

# Change to your production URL when deploying
FASTAPI_URL = "http://127.0.0.1:3000/predict_crop" 

# --- Weather Translation Logic ---
def translate_weather(condition_text):
    """
    Returns a translated weather condition. 
    Keys are English (msgid), and Django will fetch the Malayalam (msgstr) 
    from the .po file if the language is set to 'ml'.
    """
    translations = {
        "clear sky": _("Clear Sky"),
        "few clouds": _("Few Clouds"),
        "scattered clouds": _("Scattered Clouds"),
        "broken clouds": _("Broken Clouds"),
        "overcast clouds": _("Overcast Clouds"),
        "light rain": _("Light Rain"),
        "moderate rain": _("Moderate Rain"),
        "heavy intensity rain": _("Heavy Intensity Rain"),
        "very heavy rain": _("Very Heavy Rain"),
        "extreme rain": _("Extreme Rain"),
        "freezing rain": _("Freezing Rain"),
        "light intensity shower rain": _("Light Intensity Shower Rain"),
        "shower rain": _("Shower Rain"),
        "heavy intensity shower rain": _("Heavy Intensity Shower Rain"),
        "thunderstorm with light rain": _("Thunderstorm with Light Rain"),
        "thunderstorm with rain": _("Thunderstorm with Rain"),
        "thunderstorm with heavy rain": _("Thunderstorm with Heavy Rain"),
        "light thunderstorm": _("Light Thunderstorm"),
        "thunderstorm": _("Thunderstorm"),
        "heavy thunderstorm": _("Heavy Thunderstorm"),
        "light intensity drizzle": _("Light Intensity Drizzle"),
        "drizzle": _("Drizzle"),
        "heavy intensity drizzle": _("Heavy Intensity Drizzle"),
        "mist": _("Mist"),
        "smoke": _("Smoke"),
        "haze": _("Haze"),
        "fog": _("Fog"),
        "sand": _("Sand"),
        "dust": _("Dust"),
        "squalls": _("Squalls"),
        "tornado": _("Tornado"),
    }
    
    cleaned = condition_text.lower().strip()
    return translations.get(cleaned, condition_text)

# --- Weather Fetching Logic ---
def get_and_store_weather():
    """Fetches weather and updates the DB if today's record is missing."""
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"lat": LAT, "lon": LON, "appid": API_KEY, "units": "metric", "lang": "ml"}
    
    try:
        today = datetime.now().date()
        existing_record = WeatherHistory.objects.filter(date=today).first()
        
        if existing_record:
            return existing_record 

        response = requests.get(url, params=params, timeout=5)
        data = response.json()
        
        if data.get("cod") != 200:
            return None

        # Extract data
        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        wind_speed = data["wind"]["speed"]
        rain = data.get("rain", {}).get("1h", 0.0) * 24 
        raw_desc = data["weather"][0]["description"]
        condition_ml = translate_weather(raw_desc)
        
        # Create history record
        weather_entry = WeatherHistory.objects.create(
            temp=temp,
            humidity=humidity,
            rainfall=rain,
            region="Midland",
            condition=condition_ml,
            wind_speed=wind_speed,
            icon_code = data['weather'][0]['icon']
        )
        return weather_entry
        
    except Exception as e:
        print(f"Error in weather sync: {e}")
        return None

def get_5day_forecast():
    """Fetches 5-day forecast with icons and uses cache."""
    cached_forecast = cache.get('weather_forecast_5day')
    if cached_forecast:
        return cached_forecast

    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {"lat": LAT, "lon": LON, "appid": API_KEY, "units": "metric", "lang": "ml"}
    
    try:
        response = requests.get(url, params=params, timeout=5)
        data = response.json()
        
        if data.get("cod") != "200":
            return []
            
        daily = []
        seen_dates = set()
        
        for item in data.get("list", []):
            date_txt = item["dt_txt"].split(" ")[0]
            if "12:00:00" in item["dt_txt"] and date_txt not in seen_dates:
                raw_desc = item["weather"][0]["description"]
                icon_code = item["weather"][0]["icon"]
                
                daily.append({
                    "date": date_txt,
                    "temp": item["main"]["temp"],
                    "condition": translate_weather(raw_desc),
                    "icon_url": f"https://openweathermap.org/img/wn/{icon_code}@2x.png",
                })
                seen_dates.add(date_txt)

        cache.set('weather_forecast_5day', daily, 10800)
        return daily

    except Exception as e:
        print(f"Forecast error: {e}")
        return []

# --- 2. FastAPI Crop Prediction Logic ---
def get_crop_recommendation(lat=LAT, lon=LON, alt=10.0):
    """
    Fetches 5-year historical climate data via Open-Meteo,
    then requests the intelligent crop recommendation from the FastAPI microservice.
    """
    try:
        # 1. Fetch 5-year historical data
        end_year = datetime.now().year - 1
        start_year = end_year - 4
        
        archive_url = f"https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date={start_year}-01-01&end_date={end_year}-12-31&daily=temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum,sunshine_duration&timezone=auto"
        
        arch_res = requests.get(archive_url, timeout=10).json()
        
        yearly_data = {}
        for i, date_str in enumerate(arch_res['daily']['time']):
            year = date_str[:4]
            if year not in yearly_data:
                yearly_data[year] = {'tmean': [], 'tmin': [], 'tmax': [], 'rain': 0, 'sun': []}
                
            tmean = arch_res['daily']['temperature_2m_mean'][i]
            tmin = arch_res['daily']['temperature_2m_min'][i]
            tmax = arch_res['daily']['temperature_2m_max'][i]
            rain = arch_res['daily']['precipitation_sum'][i]
            sun = arch_res['daily']['sunshine_duration'][i]
            
            if tmean is not None:
                yearly_data[year]['tmean'].append(tmean)
                yearly_data[year]['tmin'].append(tmin)
                yearly_data[year]['tmax'].append(tmax)
                yearly_data[year]['rain'] += (rain or 0)
                yearly_data[year]['sun'].append((sun or 23400) / 3600)
                
        sequence = []
        for year in sorted(yearly_data.keys())[:5]:
            yd = yearly_data[year]
            if not yd['tmean']: continue
            
            avg_temp = np.mean(yd['tmean'])
            min_temp = np.min(yd['tmin'])
            max_temp = np.max(yd['tmax'])
            rain_sum = yd['rain']
            sun_avg = np.mean(yd['sun'])
            humidity = max(30, min(100, 100 - 5 * (max_temp - avg_temp)))
            
            sequence.append([avg_temp, min_temp, max_temp, rain_sum, humidity, sun_avg])
            
        # Ensure exactly 5 years
        while len(sequence) < 5:
            sequence.append(sequence[-1] if sequence else [27.0, 22.0, 32.0, 2500.0, 80.0, 6.5])

        # --- FIX: Define last_year here ---
        last_year = sequence[-1]

        # 4. Build payload for FastAPI
        payload = {
            "altitude": alt,
            "current_weather": {
                "temperature": last_year[0],
                "rainfall": last_year[3],
                "humidity": last_year[4],
                "sunshine_hours": last_year[5]
            },
            "previous_weather_sequence": sequence
        }

        # 5. Ping the FastAPI Server
        response = requests.post(FASTAPI_URL, json=payload, timeout=5)
        response.raise_for_status() 
        
        return response.json().get("recommended_crops", {}) 

    except Exception as e:
        print(f"Error calling FastAPI: {e}")
        return {}