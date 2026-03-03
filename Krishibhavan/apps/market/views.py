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

# from django.utils import timezone
# from .models import MarketPrice

# def market_page(request):
#     # Set the calendar to the REAL current date
#     today_date = timezone.now().date()
    
#     # We still fetch the latest date just to show a "Last Updated" hint if we want
#     latest = MarketPrice.objects.order_by('-arrival_date').first()
#     latest_date = latest.arrival_date if latest else None
    
#     return render(request, "market/market.html", {
#         "today": today_date,
#         "latest_data_date": latest_date
#     })

# def market_prices_table(request):
#     selected_date = request.GET.get('date')
    
#     if not selected_date:
#         # Default to today, but farmers usually want the last available day
#         latest = MarketPrice.objects.order_by('-arrival_date').first()
#         selected_date = latest.arrival_date if latest else timezone.now().date()

#     prices = MarketPrice.objects.filter(arrival_date=selected_date)

#     return render(
#         request,
#         "market/price_table.html",
#         {
#             "prices": prices, 
#             "is_empty": not prices.exists() 
#         }
#     )
# params = {
#         "api-key": settings.MANDI_API_KEY,
#         "format": "json",
#         "limit": 50,
#         "filters[state]": "Kerala",
#         "filters[district]": "Kottayam"
#     }
