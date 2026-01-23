from django.urls import path
from . import views

app_name = "market"

urlpatterns = [
    path("market/", views.market_page, name="market"),
    path("market/kottayam-prices/", views.kottayam_prices, name="kottayam_prices"),
]
