
from django.contrib import admin
from django.urls import path,include

urlpatterns = [
    # path('officer/',include('apps.officer.urls')),
    path("officer/", admin.site.urls),   # ✅ Django admin stays here
    path('', include('apps.farmer.urls')),
    path('accounts/', include('apps.accounts.urls')),
    path("market/", include('apps.market.urls')),
]
