from django.shortcuts import render
from datetime import date
from .models import MarketPrice

def market_page(request):
    # Find the latest date in the DB to set the default calendar value
    latest = MarketPrice.objects.order_by('-arrival_date').first()
    initial_date = latest.arrival_date if latest else date.today()
    
    return render(request, "market/market.html", {"today": initial_date})

def market_prices_table(request):
    selected_date_str = request.GET.get('date')
    
    if selected_date_str:
        selected_date = selected_date_str
    else:
        # If no date picked, default to the latest data in the DB
        latest = MarketPrice.objects.order_by('-arrival_date').first()
        selected_date = latest.arrival_date if latest else date.today()

    # --- THE FIX ---
    # We REMOVED 'market="Kottayam"'
    # We trust the DB only has Kottayam data because of your fetch script.
    prices = MarketPrice.objects.filter(arrival_date=selected_date)

    return render(
        request,
        "market/price_table.html",
        {
            "prices": prices, 
            "is_empty": not prices.exists() # Pass a flag for the template
        }
    )


# params = {
#         "api-key": settings.MANDI_API_KEY,
#         "format": "json",
#         "limit": 50,
#         "filters[state]": "Kerala",
#         "filters[district]": "Kottayam"
#     }
