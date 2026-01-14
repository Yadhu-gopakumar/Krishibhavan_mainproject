from django.shortcuts import render
import time


# Create your views here.
def farmer_home(request):


    return render(request,"pages/homepage.html")

def market_rates(request):
    time.sleep(1.5)  # ⏳ delay in seconds
    return render(request, "pages/market_rates.html")

def notifications(request):
    time.sleep(1.5)  # ⏳ delay in seconds
    return render(request, "pages/notifications.html")

def my_crops(request):
    time.sleep(1.5)  # ⏳ delay in seconds
    return render(request, "pages/my_crops.html")

def add_crop(request):
    time.sleep(1.5)  # ⏳ delay in seconds
    return render(request, "pages/add_crop.html")