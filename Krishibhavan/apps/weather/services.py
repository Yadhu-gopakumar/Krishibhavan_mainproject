import os
import requests

# API_KEY = os.getenv("OPENWEATHER_API_KEY")
API_KEY="14e359998245563168f1dd4567bc06b7"
LAT = 9.5600
LON = 76.6020

def get_nedumkunnam_weather():
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "lat": LAT,
        "lon": LON,
        "appid": API_KEY,
        "units": "metric",
    }
    return requests.get(url, params=params, timeout=5).json()

def get_5day_forecast():
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "lat": LAT,
        "lon": LON,
        "appid": API_KEY,
        "units": "metric",
    }
    data = requests.get(url, params=params, timeout=5).json()

    daily = []
    for item in data.get("list", []):
        if "12:00:00" in item["dt_txt"]:
            daily.append({
                "date": item["dt_txt"].split(" ")[0],
                "temp": item["main"]["temp"],
                "condition": item["weather"][0]["description"].title(),
            })

    return daily

