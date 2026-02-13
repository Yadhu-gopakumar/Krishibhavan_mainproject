from django.urls import path,include
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('profile/', views.profile_view, name='farmer-profile'),
    path('edit-profile/', views.edit_profile, name='edit-profile'),

    path('officer-login/', views.OfficerLoginView.as_view(), name='officer_login'),

    # Include allauth urls for the heavy lifting (password resets, mfa, etc)
    path('', include('allauth.urls')),
]
