from celery import shared_task
from .services import get_and_store_weather, get_5day_forecast
from django.core.cache import cache

@shared_task
def update_weather_data_task():
    """
    Background task to refresh current weather (DB) 
    and 5-day forecast (Redis Cache).
    """
    # 1. This updates your WeatherHistory model
    get_and_store_weather() 
    
    # 2. This updates your 5-day forecast in Redis
    # Note: We call it directly here to ensure the cache is fresh
    forecast = get_5day_forecast() 
    
    return "Weather and Forecast updated successfully."