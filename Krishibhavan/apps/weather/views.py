from django.shortcuts import render
from django.http import JsonResponse
from .models import WeatherHistory
from django.utils.translation import gettext as _
# Ensure ALL these are imported from your services file
from .services import (
    get_5day_forecast, 
    get_crop_recommendation, 
    translate_weather,
    get_and_store_weather
)

def weather_page(request):
    return render(request, "weather/dashboard.html")

from django.utils.translation import gettext_lazy as _

def get_advisory(temp, rain):
    """
    Returns an agricultural advisory based on temperature and rain.
    Wrapped in _() for multi-language support.
    """
    if rain > 20:
        return _("Heavy rain expected. Avoid pesticide spraying.")
    elif temp > 35:
        return _("High temperature. Ensure adequate irrigation.")
    else:
        return _("Weather conditions are suitable for farming.")
def current_weather_card(request):
    data = get_and_store_weather()

    if not data:
        return render(request, "weather/partials/error.html")

    if isinstance(data, WeatherHistory):
        temp = data.temp
        humidity = data.humidity
        rain = data.rainfall
        condition = translate_weather(getattr(data, 'condition', "clear sky"))
        wind = getattr(data, 'wind_speed', 0)
        icon = getattr(data, 'icon_code', "01d") # Use 'icon' consistently
    else:
        if data.get("cod") != 200:
            return render(request, "weather/partials/error.html")
        
        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        condition = translate_weather(data["weather"][0]["description"])
        wind = data["wind"]["speed"]
        icon = data["weather"][0]["icon"] # Use 'icon' consistently
        rain = data.get("rain", {}).get("1h", 0)

    # Logic for CSS classes
    alert_class = "success"
    if rain > 20: 
        alert_class = "danger"
    elif temp > 35: 
        alert_class = "warning"

    advisory = get_advisory(temp, rain)
    
    context = {
        "temp": temp,
        "humidity": humidity,
        "condition": condition,
        "wind": wind,
        # FIXED: Changed icon_code to icon
        "icon_url": f"https://openweathermap.org/img/wn/{icon}@2x.png",
        "advisory": advisory,
        # FIXED: Changed alert_status to alert_class
        "alert_class": alert_class, 
    }
    return render(request, "weather/partials/current.html", context)
# def current_weather_card(request):
#     # This was the line causing the error
#     data = get_and_store_weather()

#     if not data:
#         return render(request, "weather/partials/error.html")

#     # --- UNIFY DATA EXTRACTION ---
#     if isinstance(data, WeatherHistory):
#         temp = data.temp
#         humidity = data.humidity
#         rain = data.rainfall
#         # Use the translation helper for DB records too
#         condition = translate_weather(getattr(data, 'condition', "clear sky"))
#         wind = getattr(data, 'wind_speed', 0)
#         icon = "01d"
#     else:
#         if data.get("cod") != 200:
#             return render(request, "weather/partials/error.html")
        
#         temp = data["main"]["temp"]
#         humidity = data["main"]["humidity"]
#         # Use translation helper for fresh API data
#         condition = translate_weather(data["weather"][0]["description"])
#         wind = data["wind"]["speed"]
#         icon = data["weather"][0]["icon"]
#         rain = data.get("rain", {}).get("1h", 0)

#     # --- MULTI-LANGUAGE ADVISORY ---
#     if rain > 20:
#         advisory = _("Heavy rain expected. Avoid pesticide spraying.")
#     elif temp > 35:
#         advisory = _("High temperature. Ensure adequate irrigation.")
#     else:
#         advisory = _("Weather conditions are suitable for farming.")

#     context = {
#         "temp": temp,
#         "humidity": humidity,
#         "condition": condition, 
#         "wind": wind,
#         "icon_url": f"https://openweathermap.org/img/wn/{icon}@2x.png",
#         "advisory": advisory,
#     }
#     return render(request, "weather/partials/current.html", context)
    
def forecast_card(request):
    forecast = get_5day_forecast()
    return render(request, "weather/partials/forecast.html", {"forecast": forecast})

def crop_recommendation_card(request):
    """Calculates recommendation based on DB history"""
    rec_crop = get_crop_recommendation()
    return render(request, "weather/partials/recommendation.html", {"crop": rec_crop})

def weather_chart_data(request):
    """Returns JSON for the Chart.js graph"""
    history = WeatherHistory.objects.all().order_by('date')[:30] # Last 30 days
    data = {
        "labels": [h.date.strftime("%d-%b") for h in history],
        "temps": [h.temp for h in history],
        "rains": [h.rainfall for h in history]
    }
    return JsonResponse(data)