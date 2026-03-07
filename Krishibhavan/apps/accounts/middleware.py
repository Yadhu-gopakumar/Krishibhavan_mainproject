from django.utils import translation
from django.conf import settings

# In Django, the session key for language is literally '_language'
LANGUAGE_SESSION_KEY = '_language'

class ForceDefaultLanguageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        
        # 1. FORCE ENGLISH: For Admin and Officer paths
        if path.startswith('/admin/') or path.startswith('/officer/'):
            translation.activate('en')
            request.LANGUAGE_CODE = 'en'
        
        # 2. DEFAULT MALAYALAM: For Public home, Farmers, and unauthenticated users
        else:
            # Check if a user has already manually clicked "English" or "Malayalam"
            user_pref = None
            if hasattr(request, 'session'):
                user_pref = request.session.get(LANGUAGE_SESSION_KEY)
            
            if not user_pref:
                user_pref = request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME)

            # If NO preference exists (first-time visit), force Malayalam
            if not user_pref:
                translation.activate('ml')
                request.LANGUAGE_CODE = 'ml'
            else:
                # If they already picked a language, respect it
                translation.activate(user_pref)
                request.LANGUAGE_CODE = user_pref

        response = self.get_response(request)
        return response