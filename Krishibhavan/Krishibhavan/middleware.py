from django.conf import settings

class ForceDefaultLanguageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Check if the user has a language cookie set by the language switcher
        if settings.LANGUAGE_COOKIE_NAME not in request.COOKIES:
            # If no cookie exists, they are a new visitor.
            # Delete their browser's language preference so Django 
            # is forced to use your LANGUAGE_CODE ('ml').
            if 'HTTP_ACCEPT_LANGUAGE' in request.META:
                del request.META['HTTP_ACCEPT_LANGUAGE']
                
        return self.get_response(request)