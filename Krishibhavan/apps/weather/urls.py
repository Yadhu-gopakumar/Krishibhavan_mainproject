from django.urls import path
from .views import (
    weather_page, current_weather_card, forecast_card, 
    crop_recommendation_card, weather_chart_data
)

urlpatterns = [
    path("weather/", weather_page, name="weather"),
    path("weather/current/", current_weather_card, name="weather-current"),
    path("weather/forecast/", forecast_card, name="weather-forecast"),
    path("weather/recommendation/", crop_recommendation_card, name="weather-recommendation"),
    path("weather/chart-data/", weather_chart_data, name="weather-chart-data"),
]