from django.shortcuts import render
from .services import get_nedumkunnam_weather, get_5day_forecast

def weather_page(request):
    return render(request, "weather/dashboard.html")


def current_weather_card(request):
    data = get_nedumkunnam_weather()

    if data.get("cod") != 200:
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
    return render(
        request,
        "weather/partials/forecast.html",
        {"forecast": forecast},
    )
