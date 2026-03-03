import os
import requests
import numpy as np
import pandas as pd
# import tensorflow as tf
import joblib
from datetime import datetime
from django.conf import settings
from .models import WeatherHistory
from django.utils.translation import gettext_lazy as _

# API_KEY = os.getenv("OPENWEATHER_API_KEY")
API_KEY="14e359998245563168f1dd4567bc06b7"
LAT = 9.5600
LON = 76.6020


def translate_weather(condition_text):
    """
    Returns a translated weather condition. 
    Keys are English (msgid), and Django will fetch the Malayalam (msgstr) 
    from the .po file if the language is set to 'ml'.
    """
    translations = {
        # Group 80x: Clouds & Clear
        "clear sky": _("Clear Sky"),
        "few clouds": _("Few Clouds"),
        "scattered clouds": _("Scattered Clouds"),
        "broken clouds": _("Broken Clouds"),
        "overcast clouds": _("Overcast Clouds"),

        # Group 5xx: Rain
        "light rain": _("Light Rain"),
        "moderate rain": _("Moderate Rain"),
        "heavy intensity rain": _("Heavy Intensity Rain"),
        "very heavy rain": _("Very Heavy Rain"),
        "extreme rain": _("Extreme Rain"),
        "freezing rain": _("Freezing Rain"),
        "light intensity shower rain": _("Light Intensity Shower Rain"),
        "shower rain": _("Shower Rain"),
        "heavy intensity shower rain": _("Heavy Intensity Shower Rain"),

        # Group 2xx: Thunderstorm
        "thunderstorm with light rain": _("Thunderstorm with Light Rain"),
        "thunderstorm with rain": _("Thunderstorm with Rain"),
        "thunderstorm with heavy rain": _("Thunderstorm with Heavy Rain"),
        "light thunderstorm": _("Light Thunderstorm"),
        "thunderstorm": _("Thunderstorm"),
        "heavy thunderstorm": _("Heavy Thunderstorm"),

        # Group 3xx: Drizzle
        "light intensity drizzle": _("Light Intensity Drizzle"),
        "drizzle": _("Drizzle"),
        "heavy intensity drizzle": _("Heavy Intensity Drizzle"),

        # Group 7xx: Atmosphere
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
    # If the condition isn't in our list, return the original text
    return translations.get(cleaned, condition_text)

def get_and_store_weather():
    """Fetches weather and updates the DB if today's record is missing."""
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"lat": LAT, "lon": LON, "appid": API_KEY, "units": "metric", "lang": "ml"}
    
    try:
        # Check if record already exists to avoid unnecessary API calls
        today = datetime.now().date()
        existing_record = WeatherHistory.objects.filter(date=today).first()
        
        if existing_record:
            return existing_record # Return the DB record directly

        response = requests.get(url, params=params, timeout=5)
        data = response.json()
        
        if data.get("cod") != 200:
            return None

        # Data Extraction
        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        wind_speed = data["wind"]["speed"]
        rain = data.get("rain", {}).get("1h", 0.0) * 24 
        raw_desc = data["weather"][0]["description"]
        condition_ml = translate_weather(raw_desc)
        icon_code = data['weather'][0]['icon']
        # Creating the history record for ML and UI
        # Note: Added default soil parameters as per your model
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

from django.core.cache import cache # Import Django's cache

def get_5day_forecast():
    """Fetches 5-day forecast with icons and uses cache."""
    
    # 1. Check Redis/Cache first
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
            # Picking mid-day weather for the forecast
            if "12:00:00" in item["dt_txt"] and date_txt not in seen_dates:
                raw_desc = item["weather"][0]["description"]
                icon_code = item["weather"][0]["icon"] # Get icon code (e.g. '10d')
                
                daily.append({
                    "date": date_txt,
                    "temp": item["main"]["temp"],
                    "condition": translate_weather(raw_desc),
                    "icon_url": f"https://openweathermap.org/img/wn/{icon_code}@2x.png",
                })
                seen_dates.add(date_txt)

        # 3. Cache the result for 3 hours
        cache.set('weather_forecast_5day', daily, 10800)
        return daily

    except Exception as e:
        print(f"Forecast error: {e}")
        return []
# --- 2. LSTM Prediction Logic ---

# Load ML artifacts once (Global scope to avoid reloading on every request)
MODEL_PATH = os.path.join(settings.BASE_DIR, 'apps/weather/ml_models/lstm_crop_model.h5')
SCALER_PATH = os.path.join(settings.BASE_DIR, 'apps/weather/ml_models/scaler.pkl')
ENCODER_PATH = os.path.join(settings.BASE_DIR, 'apps/weather/ml_models/label_encoder.pkl')

try:
    # import tensorflow as tf

    # model = tf.keras.models.load_model(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    label_encoder = joblib.load(ENCODER_PATH)
    print("LSTM Model Loaded Successfully.")
except Exception as e:
    print(f"Warning: ML Models not found. Prediction will fail. {e}")
    model, scaler, label_encoder = None, None, None

def get_crop_recommendation():
    """
    Prepares the last 6 months of data and feeds it to the LSTM.
    If not enough data, it uses padding or mock averages.
    """
    if not model:
        return "Model not loaded"

    # Fetch last 6 records (simulate 6 months by taking last 6 entries)
    # In production, you might group by month.
    history = WeatherHistory.objects.all().order_by('-date')[:6]
    
    if len(history) < 1:
        return "Insufficient Data"

    data_list = []
    for record in reversed(history): # Chronological order
        # Ensure 'Region_Midland' matches your OneHotEncoder logic
        # This list MUST match the exact order of features used during training
        # [Temp, Rain, Humid, pH, N, P, K, Region_Coastal, Region_Highland, Region_Midland]
        
        # Note: You need to align this vector exactly with your training code
        row = [
            record.temp, 
            record.rainfall, 
            record.humidity, 
            record.soil_ph, 
            record.nitrogen, 
            record.phosphorus, 
            record.potassium,
            0.0, # Coastal
            0.0, # Highland
            1.0  # Midland (Nedumkunnam)
        ]
        data_list.append(row)

    # Pad if less than 6 records (copy the first record)
    while len(data_list) < 6:
        data_list.insert(0, data_list[0])

    # Convert to numpy and scale
    input_data = np.array(data_list)
    
    # Scale features (ensure scaler was fitted on 10 columns)
    input_scaled = scaler.transform(input_data)
    
    # Reshape for LSTM: (1 sample, 6 time steps, 10 features)
    input_seq = input_scaled.reshape(1, 6, 10)
    
    # Predict
    pred_probs = model.predict(input_seq)
    pred_class_idx = np.argmax(pred_probs, axis=1)[0]
    crop_name = label_encoder.inverse_transform([pred_class_idx])[0]
    
    return crop_name

# import os
# import joblib
# import numpy as np
# import tensorflow as tf # Ensure this is active
# from django.conf import settings
# from .models import WeatherHistory

# # Paths
# MODEL_PATH = os.path.join(settings.BASE_DIR, 'apps/weather/ml_models/lstm_crop_model.h5')
# SCALER_PATH = os.path.join(settings.BASE_DIR, 'apps/weather/ml_models/scaler.pkl')
# ENCODER_PATH = os.path.join(settings.BASE_DIR, 'apps/weather/ml_models/label_encoder.pkl')

# # Global variables
# model, scaler, label_encoder = None, None, None

# try:
#     # UNCOMMENT THESE LINES
#     model = tf.keras.models.load_model(MODEL_PATH)
#     scaler = joblib.load(SCALER_PATH)
#     label_encoder = joblib.load(ENCODER_PATH)
#     print("✅ LSTM Model & Scalers Loaded Successfully.")
# except Exception as e:
#     print(f"❌ Warning: ML Models not found. {e}")

# def get_crop_recommendation():
#     if model is None:
#         return "Model not loaded"

#     # Get last 6 entries
#     history = WeatherHistory.objects.all().order_by('-date')[:6]
#     if not history.exists():
#         return "Insufficient Data"

#     try:
#         data_list = []
#         for record in reversed(history):
#             row = [
#                 record.temp, record.rainfall, record.humidity, 
#                 record.soil_ph, record.nitrogen, record.phosphorus, record.potassium,
#                 0.0, 0.0, 1.0  # Region_Midland
#             ]
#             data_list.append(row)

#         # Pad to match LSTM input shape (6 timesteps)
#         while len(data_list) < 6:
#             data_list.insert(0, data_list[0])

#         input_data = np.array(data_list)
#         input_scaled = scaler.transform(input_data)
#         input_seq = input_scaled.reshape(1, 6, 10) # [Batch, Timesteps, Features]
        
#         # Predict
#         pred_probs = model.predict(input_seq, verbose=0) # verbose=0 keeps logs clean
#         pred_class_idx = np.argmax(pred_probs, axis=1)[0]
#         return label_encoder.inverse_transform([pred_class_idx])[0]

#     except Exception as e:
#         print(f"Prediction Error: {e}")
#         return "Insufficient Data"