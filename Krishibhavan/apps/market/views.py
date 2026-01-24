import requests
from django.conf import settings
from django.shortcuts import render
from django.http import HttpResponse

API_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"

def market_page(request):
    return render(request, "market/market.html")


def kottayam_prices(request):
    params = {
        "api-key": settings.MANDI_API_KEY,
        "format": "json",
        "limit": 50,
        "filters[state]": "Kerala",
        "filters[market]": "Kottayam"
    }


    response = requests.get(API_URL, params=params)
    data = response.json()

    # print(data)   👈 DEBUG

    return render(
        request,
        "market/price_table.html",
        {"prices": data.get("records", [])}
    )
