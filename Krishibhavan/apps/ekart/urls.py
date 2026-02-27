from django.urls import path
from . import views


app_name='ekart'
urlpatterns = [

    path('ekart-home', views.ekart_home, name='ekart-home'),
    path('add-ekart-item', views.add_ekart_item, name='add-ekart-item'),
    path("ekart/delete/<int:item_id>/", views.delete_ekart_item, name="delete-ekart-item"),

]