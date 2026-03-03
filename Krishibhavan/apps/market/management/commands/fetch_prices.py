import requests
import time  # Import time for sleep
from django.core.management.base import BaseCommand
from django.conf import settings
from datetime import datetime
from apps.market.models import MarketPrice
from django.utils import timezone

class Command(BaseCommand):
    help = 'Fetches data where District=Kottayam OR Market=Kottayam'

    def handle(self, *args, **kwargs):
        api_url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
        
        filter_sets = [
            {"filters[district]": "Kottayam"},
            {"filters[market]": "Kottayam"},
        ]

        total_saved = 0

        for current_filter in filter_sets:
            params = {
                "api-key": settings.MANDI_API_KEY,
                "format": "json",
                "limit": 100,
                "filters[state]": "Kerala",
            }
            params.update(current_filter)

            self.stdout.write(f"Fetching with filter: {current_filter}...")

            try:
                # --- FIX 1: Add timeout (10 seconds) ---
                response = requests.get(api_url, params=params, timeout=10)
                
                if response.status_code != 200:
                    self.stdout.write(self.style.ERROR(f"Server returned status {response.status_code}"))
                    continue

                data = response.json()
                records = data.get("records", [])

                for item in records:
                    try:
                        date_obj = datetime.strptime(item['arrival_date'], "%d/%m/%Y").date()
                    except ValueError:
                        date_obj = timezone.now().date()

                    obj, created = MarketPrice.objects.update_or_create(
                        market=item['market'],
                        commodity=item['commodity'],
                        variety=item['variety'],
                        arrival_date=date_obj,
                        defaults={
                            'state': item['state'],
                            'district': item['district'],
                            'min_price': item['min_price'],
                            'max_price': item['max_price'],
                            'modal_price': item['modal_price'],
                        }
                    )
                    if created:
                        total_saved += 1
                
                self.stdout.write(f"Processed {len(records)} records.")

            except requests.exceptions.Timeout:
                self.stdout.write(self.style.ERROR("Request timed out. Server is slow."))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error: {e}"))

            # --- FIX 2: Wait 2 seconds before the next request ---
            time.sleep(2) 

        self.stdout.write(self.style.SUCCESS(f"Done! Total new records saved: {total_saved}"))