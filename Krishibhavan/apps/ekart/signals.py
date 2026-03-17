# apps/ekart/signals.py
import os
from django.db.models.signals import post_delete
from django.dispatch import receiver
from .models import EkartItem

@receiver(post_delete, sender=EkartItem)
def delete_item_thumbnails(sender, instance, **kwargs):
    # Check if the image field exists and has a value
    if instance.image:
        try:
            # Get the path to the thumbnail file
            # ImageKit Spec fields have a .path property if the file exists
            if hasattr(instance, 'image_thumbnail'):
                cache_file = instance.image_thumbnail
                if cache_file:
                    # We delete the file directly from storage using its name
                    cache_file.storage.delete(cache_file.name)
        except Exception as e:
            # We wrap this in a try-except so a thumbnail error 
            # never crashes the actual item deletion
            print(f"Thumbnail deletion failed: {e}")