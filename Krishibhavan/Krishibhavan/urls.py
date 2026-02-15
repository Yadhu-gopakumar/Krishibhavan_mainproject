
from django.contrib import admin
from django.urls import path,include
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    # path('officer/',include('apps.officer.urls')),
    path("admin/", admin.site.urls), 
    path('accounts/', include('apps.accounts.urls')),
    path('account/', include('allauth.urls')),      # This provides 'account_signup' and others
    path("officer/", include('apps.officer.urls')),  

    path('account/mfa/', include('allauth.mfa.urls')),

    path('', include('apps.farmer.urls')),
    path('', include('apps.weather.urls')),
    path("market/", include('apps.market.urls')),
    path("ekart/", include('apps.ekart.urls')),

]
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )