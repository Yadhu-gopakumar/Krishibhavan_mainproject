from django.urls import path
from . import views

app_name = "officer"

urlpatterns = [
    path("", views.officer_home, name="officer-home"),

    path("farmers/", views.farmer_list, name="farmer-list"),
    path("work-diary/", views.work_diary, name="work-diary"),
    path("groups/", views.group_list, name="group-list"),
    path("schemes/", views.scheme_list, name="scheme-list"),
    path("crops/", views.crop_list, name="crop-list"),
    path("cash-memo/", views.cash_memo, name="cash-memo"),
    path('farmers/export/', views.export_farmers_excel, name='export-farmers'),
    path('schemes/add/', views.manage_scheme, name='scheme-add'),
    path('schemes/edit/<int:pk>/', views.manage_scheme, name='scheme-edit'),
    path('schemes/delete/<int:pk>/', views.delete_scheme, name='scheme-delete'),
    path('schemes/<int:pk>/manage/', views.scheme_detail_and_scan, name='scheme-detail'),
    path('schemes/<int:pk>/export/', views.export_scheme_farmers_excel, name='scheme-export'),
    path('schemes/<int:scheme_id>/remove/<int:farmer_id>/', views.remove_farmer_from_scheme, name='remove-farmer'),

# Notification Management
    path('notifications/', views.notification_list, name='notification-list'),
    path('notifications/delete/<int:pk>/', views.delete_notification, name='notification-delete'),
    path('notifications/add/', views.create_notification, name='notification-add'),

]

