from django.shortcuts import render
from django.http import JsonResponse
from .services import get_and_store_weather, get_5day_forecast, get_crop_recommendation
from .models import WeatherHistory

def weather_page(request):
    return render(request, "weather/dashboard.html")

def current_weather_card(request):
    # This now fetches AND saves to DB
    data = get_and_store_weather()

    if not data or data.get("cod") != 200:
        return render(request, "weather/partials/error.html")

    rain = data.get("rain", {}).get("1h", 0)
    if rain > 20:
        advisory = "Heavy rain expected. Avoid pesticide spraying."
    elif data["main"]["temp"] > 35:
        advisory = "High temperature. Ensure adequate irrigation."
    else:
        advisory = "Weather conditions are suitable for farming."

    context = {
        "temp": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "condition": data["weather"][0]["description"].title(),
        "wind": data["wind"]["speed"],
        "advisory": advisory,
    }
    return render(request, "weather/partials/current.html", context)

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