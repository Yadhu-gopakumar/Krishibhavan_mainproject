from django.core.management.base import BaseCommand
from apps.weather.models import WeatherHistory
from datetime import datetime, timedelta
import numpy as np
import random

class Command(BaseCommand):
    help = 'Populates WeatherHistory with 6 months of synthetic seasonal data'

    def handle(self, *args, **kwargs):
        # Configuration
        DAYS_TO_GENERATE = 200 # Slightly more than 6 months
        base_date = datetime.now().date()
        
        # Clear existing data to avoid duplicates/mess
        WeatherHistory.objects.all().delete()
        self.stdout.write(self.style.WARNING('Cleared old weather data...'))

        # Seasonality Parameters (Matching your training data logic)
        # Temp peaks in April/May (Month 4/5)
        # Rain peaks in June/July (Month 6/7)
        
        count = 0
        for i in range(DAYS_TO_GENERATE):
            current_date = base_date - timedelta(days=i)
            month = current_date.month
            
            # --- 1. Realistic Seasonal Weather ---
            
            # Temperature: -2.5 * cos(...) creates a peak around April
            temp_seasonality = -2.5 * np.cos((month - 1) * 2 * np.pi / 12)
            base_temp = 27 + temp_seasonality
            final_temp = base_temp + np.random.normal(0, 0.8) # Add noise
            final_temp = np.clip(final_temp, 22, 36)

            # Rainfall: Peaks in June/July (SW Monsoon) and Oct (NE Monsoon)
            rain_sw = 15 * np.exp(-0.5 * ((month - 7) / 1.5) ** 2)
            rain_ne = 5 * np.exp(-0.5 * ((month - 10) / 1.0) ** 2)
            base_rain = (rain_sw + rain_ne) * 20 # Scaling factor
            final_rain = base_rain + np.random.normal(0, 15)
            final_rain = max(0, final_rain)

            # Humidity: Higher in monsoon
            humid_seasonality = 5 if (month >= 6 and month <= 11) else -5
            final_humid = 80 + humid_seasonality + np.random.normal(0, 3)
            final_humid = np.clip(final_humid, 60, 99)

            # --- 2. Soil Parameters (Varying slightly) ---
            # These are critical because your LSTM expects 10 features!
            final_ph = 6.0 + np.random.normal(0, 0.2)
            N = max(50, int(np.random.normal(150, 20)))
            P = max(10, int(np.random.normal(50, 10)))
            K = max(50, int(np.random.normal(180, 20)))

            # Create Record
            WeatherHistory.objects.create(
                date=current_date,
                region="Midland", # Nedumkunnam is Midland
                temp=round(final_temp, 2),
                rainfall=round(final_rain, 2),
                humidity=round(final_humid, 2),
                soil_ph=round(final_ph, 2),
                nitrogen=N,
                phosphorus=P,
                potassium=K
            )
            count += 1

        self.stdout.write(self.style.SUCCESS(f'Successfully created {count} days of weather data!'))