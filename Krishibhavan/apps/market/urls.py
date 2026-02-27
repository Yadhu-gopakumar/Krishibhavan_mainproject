from django.urls import path
from . import views

app_name = "market"

urlpatterns = [
    path("market/", views.market_page, name="market"),
    path("market/prices-table/", views.market_prices_table, name="prices_table"),
]