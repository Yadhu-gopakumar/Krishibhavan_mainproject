from django.urls import path
from . import views


app_name='farmer'
urlpatterns = [
    path('', views.farmer_home,name='home'),
    path('notifications', views.notifications,name='notifications'),
    path('marketrates', views.market_rates,name='marketrates'),
    # path('application-form', views.application_form, name='application_form'),
    path(
        'application-form',
        views.application_form,
        name='application_form'
    ),
    path(
        'application-form/pdf',
        views.application_form_pdf,
        name='application_form_pdf'
    ),
]