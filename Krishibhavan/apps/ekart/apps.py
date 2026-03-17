from django.apps import AppConfig


class EkartConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.ekart'

    def ready(self):
        import apps.ekart.signals  # This line triggers the registration