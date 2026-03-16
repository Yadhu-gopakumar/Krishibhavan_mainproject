from django.urls import path
from . import views

app_name = "officer"

urlpatterns = [
    path("", views.officer_home, name="officer-home"),

    path("farmers/", views.farmer_list, name="farmer-list"),
    path('farmers/export/', views.export_farmers_excel, name='export-farmers'),
    path('add-farmer/', views.add_farmer, name='add-farmer'),
    path('delete-farmer/<int:farmer_id>/', views.delete_farmer, name='delete-farmer'),


    path("work-diary/", views.work_diary, name="work-diary"),
    path("groups/", views.group_list, name="group-list"),
    path("manage-group/", views.manage_group, name="manage-group"),
    path('delete-group/<int:farmer_id>/', views.delete_group, name='delete-group'),

    path("e-market/", views.emarket_view, name="e-market"),
    path("delete_kart_item/<int:pk>/", views.delete_kart_item, name="delete-kart-item"),

    path("schemes/", views.scheme_list, name="scheme-list"),
    path("crops/", views.crop_list, name="crop-list"),
    path("cash-memo/", views.cash_memo, name="cash-memo"),
    path('schemes/add/', views.manage_scheme, name='scheme-add'),
    path('schemes/edit/<int:pk>/', views.manage_scheme, name='scheme-edit'),
    path('schemes/delete/<int:pk>/', views.delete_scheme, name='scheme-delete'),
    path('schedule_visit/', views.schedule_visit_view, name='schedule-visit'),
    path('visit/delete/<int:pk>/', views.delete_field_visit, name='delete-visit'),

    path('schemes/<int:pk>/manage/', views.scheme_detail_and_scan, name='scheme-detail'),
    path('schemes/<int:pk>/export/', views.export_scheme_farmers_excel, name='scheme-export'),
    path('schemes/<int:scheme_id>/remove/<int:farmer_id>/', views.remove_farmer_from_scheme, name='remove-farmer'),

# Notification Management
    path('notifications/', views.notification_list, name='notification-list'),
    path('notifications/delete/<int:pk>/', views.delete_notification, name='notification-delete'),
    path('notifications/add/', views.create_notification, name='notification-add'),

    path('work-diary/', views.work_diary, name='work-diary'),
    path('work-diary/export/', views.export_work_diary, name='export-work-diary'),
    path('work-diary/delete/<int:entry_id>/', views.delete_work_diary_entry, name='delete-work-diary'),

    path('queries/', views.chat_queries_list, name='chat-queries'),
    path('queries/<int:message_id>/reply/', views.reply_to_query, name='reply-to-query'),

    path('plot-modal/<int:farmer_id>/', views.officer_plot_modal, name='officer_plot_modal'),
    path('download-form/<int:farmer_id>/', views.download_form_check, name='download_form_check'),
    path('gallery/', views.gallery_management, name='gallery_management'),
    path('gallery/<int:id>/', views.gallery_item_management, name='gallery_item_management'),
    path("gallery/delete/<int:id>/", views.delete_gallery_item, name="delete_gallery_item"),
]

