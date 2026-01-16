from django.urls import path
from . import views


app_name='farmer'
urlpatterns = [
    path('', views.farmer_home,name='home'),
    path('notifications', views.notifications,name='notifications'),
    path('marketrates', views.market_rates,name='marketrates'),
    path('my-crops', views.my_crops, name='my-crops'),
    path('crop/addcrop/', views.add_crop, name='add-crop'),
    path('crop/addplot/', views.add_plot, name='add-plot'),
]