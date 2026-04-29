from django.contrib import admin
from django.urls import path,include
from django.conf import settings
from django.conf.urls.static import static
from django.views.i18n import set_language
from django.conf.urls.i18n import i18n_patterns
from django.shortcuts import redirect
from django.contrib.staticfiles.storage import staticfiles_storage
from django.views.generic.base import RedirectView
from apps.farmer import views as farmer_views # Import the view directly

def redirect_to_login(request):
    return redirect('accounts:login') 

def home_dispatcher(request):
    if request.user.is_authenticated:
        role = getattr(request.user, 'role', None)

        if role in ['officer', 'sub_officer']:
            return redirect('officer:officer-home')
        elif role == 'farmer':
            return redirect('farmer:home')

        return redirect('accounts:login')  # fallback

    # NOT logged in → public landing page
    return redirect('farmer:home')


urlpatterns = [
    path('captcha/', include('captcha.urls')),

    path("i18n/setlang/", set_language, name="set_language"),
    path("", home_dispatcher, name='root-home'),
    

    path('accounts/signup/', redirect_to_login),
    path('account/signup/', redirect_to_login),
    path('account/login/', redirect_to_login),

    path("admin/", admin.site.urls), 
    path('accounts/', include('apps.accounts.urls')),
    path('account/', include('allauth.urls')),      
    path("officer/", include('apps.officer.urls')),  

    path('account/mfa/', include('allauth.mfa.urls')),
    path('favicon.ico', RedirectView.as_view(url=staticfiles_storage.url('images/favicon.ico'))),
    
    path("farmer/application-form/pdf/", farmer_views.application_form_pdf, name="direct_pdf_download"),
    path("farmer/application-form-2/pdf/", farmer_views.application_form_2_pdf, name="direct_pdf_2_download"),
]
# ALL user-facing apps go INSIDE i18n_patterns
urlpatterns += i18n_patterns(
    path("farmer/", include("apps.farmer.urls")),
    path("weather/", include("apps.weather.urls")),
    path("market/", include("apps.market.urls")),
    path("ekart/", include("apps.ekart.urls")),
    path("chat/", include("apps.chatbot.urls")),
)

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
