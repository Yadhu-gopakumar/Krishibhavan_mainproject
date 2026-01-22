from django.urls import path
from .views import forecast_card, current_weather_card, weather_page

urlpatterns = [
    path("weather/", weather_page, name="weather"),
    path("weather/current/", current_weather_card, name="weather-current"),
    path("weather/forecast/", forecast_card, name="weather-forecast"),
]
