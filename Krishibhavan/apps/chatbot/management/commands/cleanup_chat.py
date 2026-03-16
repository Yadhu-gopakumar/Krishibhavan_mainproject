from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from chatbot.models import ChatMessage  # Ensure the import matches your app name

class Command(BaseCommand):
    help = 'Deletes chat messages older than 14 days to improve performance'

    def handle(self, *args, **options):
        # 1. Define the cutoff (14 days ago)
        cutoff_date = timezone.now() - timedelta(days=14)
        
        # 2. Filter messages older than the cutoff
        old_messages = ChatMessage.objects.filter(created_at__lt=cutoff_date)
        
        # 3. Perform the deletion
        count = old_messages.count()
        old_messages.delete()

        self.stdout.write(
            self.style.SUCCESS(f'Cleanup complete: Removed {count} old messages.')
        )