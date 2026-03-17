from django.shortcuts import render
from django.http import JsonResponse
from .models import WeatherHistory
from django.utils.translation import gettext as _

from django.core.cache import cache
from django.utils.translation import gettext_lazy as _


from .services import (
    get_5day_forecast, 
    get_crop_recommendation, 
    translate_weather,
    get_and_store_weather
)

def get_cached_weather():
    cache_key = "current_weather"
    weather = cache.get(cache_key)

    if weather is not None: # Explicitly check for None
        return weather

    weather = get_and_store_weather()

    # Only cache if we actually got data back
    if weather:
        cache.set(cache_key, weather, 600) 

    return weather

def weather_page(request):
    return render(request, "weather/dashboard.html")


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
    data = get_cached_weather()
    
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

def forecast_card(request):
    forecast = cache.get("forecast")

    if not forecast:
        forecast = get_5day_forecast()
        cache.set("forecast", forecast, 3600)  # 1 hour

    return render(request, "weather/partials/forecast.html", {"forecast": forecast})

def crop_recommendation_card(request):
    try:
        # Try to get the data from FastAPI
        grouped_crops = get_crop_recommendation(lat=10.0, lon=76.2, alt=10.0)
        
        # If it returns empty/None, force an error message
        if not grouped_crops:
            return render(request, "weather/partials/recommendation.html", {
                "error_message": "Error in ML service",
                "grouped_crops": None
            })
            
        return render(request, "weather/partials/recommendation.html", {"grouped_crops": grouped_crops})

    except Exception as e:
        # If it crashes (Connection Error), show this in the UI!
        return render(request, "weather/partials/recommendation.html", {
            "error_message": "Could not connect to the ML API. Is it running?",
            "grouped_crops": None
        })

def weather_chart_data(request):

    data = cache.get("weather_chart")

    if not data:

        history = WeatherHistory.objects.all().order_by('date')[:30]

        data = {
            "labels": [h.date.strftime("%d-%b") for h in history],
            "temps": [h.temp for h in history],
            "rains": [h.rainfall for h in history]
        }

        cache.set("weather_chart", data, 1800)

    return JsonResponse(data)