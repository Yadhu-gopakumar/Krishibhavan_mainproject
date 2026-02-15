from django.urls import path
from . import views

app_name="chatbot"
urlpatterns = [
    path('', views.chat_home, name='chat_home'),
    path("predict/", views.predict_api, name="predict_api"), 
]
