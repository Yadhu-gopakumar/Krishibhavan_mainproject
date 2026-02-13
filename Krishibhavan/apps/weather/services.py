import os
import requests
import numpy as np
import pandas as pd
import tensorflow as tf
import joblib
from datetime import datetime
from django.conf import settings
from .models import WeatherHistory

<<<<<<< Updated upstream
API_KEY = os.getenv("OPENWEATHER_API_KEY")

=======
# API Config
API_KEY = "14e359998245563168f1dd4567bc06b7"
>>>>>>> Stashed changes
LAT = 9.5600
LON = 76.6020

# --- 1. Weather Fetching & Storage ---

def get_and_store_weather():
    """Fetches current weather and saves it to DB if no record exists for today."""
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"lat": LAT, "lon": LON, "appid": API_KEY, "units": "metric"}
    
    try:
        response = requests.get(url, params=params, timeout=5)
        data = response.json()
        
        if data.get("cod") != 200:
            return None

        # Extract data
        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        rain = data.get("rain", {}).get("1h", 0.0) * 24 # Estimate daily rain from 1h

        # Save to DB (Prevent duplicate entries for the same day)
        today = datetime.now().date()
        if not WeatherHistory.objects.filter(date=today).exists():
            WeatherHistory.objects.create(
                temp=temp,
                humidity=humidity,
                rainfall=rain,
                region="Midland"
            )
        
        return data
    except Exception as e:
        print(f"Error fetching weather: {e}")
        return None

def get_5day_forecast():
    """Existing forecast logic... (keep your code here)"""
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {"lat": LAT, "lon": LON, "appid": API_KEY, "units": "metric"}
    data = requests.get(url, params=params, timeout=5).json()
    
    daily = []
    seen_dates = set()
    for item in data.get("list", []):
        date_txt = item["dt_txt"].split(" ")[0]
        if "12:00:00" in item["dt_txt"] and date_txt not in seen_dates:
            daily.append({
                "date": date_txt,
                "temp": item["main"]["temp"],
                "condition": item["weather"][0]["description"].title(),
            })
            seen_dates.add(date_txt)
    return daily

# --- 2. LSTM Prediction Logic ---

# Load ML artifacts once (Global scope to avoid reloading on every request)
MODEL_PATH = os.path.join(settings.BASE_DIR, 'apps/weather/ml_models/lstm_crop_model.h5')
SCALER_PATH = os.path.join(settings.BASE_DIR, 'apps/weather/ml_models/scaler.pkl')
ENCODER_PATH = os.path.join(settings.BASE_DIR, 'apps/weather/ml_models/label_encoder.pkl')

try:
    model = tf.keras.models.load_model(MODEL_PATH)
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