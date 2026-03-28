from django.urls import path
from . import views


app_name='farmer'
urlpatterns = [
    path('', views.farmer_home,name='home'),
    path('notifications', views.notifications,name='notifications'),
    path('marketrates', views.market_rates,name='marketrates'),
    path('schemes', views.farmer_schemes_view,name='schemes'),
    path('gallery', views.gallery,name='gallery'),


    path(
        'application-form',
        views.application_form,
        name='application_form'
    ),
    path(
        'application-form/check',
        views.application_form_check,
        name='application_form_check'
    ),
    path(
        'application-form/pdf',
        views.application_form_pdf,
        name='application_form_pdf'
    ),
    path('application-form-2/', views.application_form_2, name='application_form_2'),
    path('application-form-2/pdf/', views.application_form_2_pdf, name='application_form_2_pdf'),

    path('my-crops', views.my_crops, name='my-crops'),
    path('crop/addcrop/<int:plot_id>/', views.add_crop, name='add-crop'),
    path('crop/addplot', views.add_plot, name='add-plot'),
    path('crop/deleteplot/<int:plot_id>/', views.delete_plot, name='delete-plot'),
    path('crop/editplot/<int:plot_id>/', views.edit_plot, name='edit-plot'),
    path('crop/deletecrop/<int:crop_id>/', views.delete_crop, name='delete-crop'),
    path('crop/editcrop/<int:crop_id>/', views.edit_crop, name='edit-crop'),
    path('contact', views.contact, name='contact'),
]