from django.db import models
from imagekit.models import ProcessedImageField, ImageSpecField
from imagekit.processors import ResizeToFit

class EkartItem(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    crop_name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.IntegerField()
    unit = models.CharField(max_length=20)
    phone = models.CharField(max_length=15)
    location = models.CharField(max_length=100)
    description = models.TextField()
# This ensures that if the JS fails, the server still saves a tiny file.
    image = ProcessedImageField(
        upload_to="ekart/",
        processors=[ResizeToFit(1024, 1024)],
        format='WEBP',
        options={'quality': 70},
        blank=True,
        null=True
    )

    # 2. Thumbnail for the Listing Page
    # This prevents the E-kart home page from loading slowly.
    image_thumbnail = ImageSpecField(
        source='image',
        processors=[ResizeToFit(300, 300)],
        format='WEBP',
        options={'quality': 60}
    )

    created_at = models.DateTimeField(auto_now_add=True)
