from django.db import models
from django.contrib.auth.models import User
from django.conf import settings
import urllib.parse as urlparse
from urllib.parse import urlparse, parse_qs
from django.utils import timezone
from django.contrib.auth import get_user_model

from imagekit.processors import ResizeToFill
from imagekit.models import ImageSpecField # Change this import
import os 

User = get_user_model()


class Notification(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    pdf = models.FileField(upload_to="notifications/pdfs/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class GalleryItem(models.Model):
    MEDIA_CHOICES = [
        ('image', 'Image'),
        ('video', 'Video'),
    ]

    title = models.CharField(max_length=150, blank=True)
    description=models.TextField(blank=True)
    media_type = models.CharField(max_length=10, choices=MEDIA_CHOICES, default='image')
    image = models.ImageField(upload_to="gallery/", blank=True, null=True)
    video_url = models.URLField(max_length=300, blank=True, null=True, help_text="Enter YouTube Video URL")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    thumbnail = ImageSpecField(
        source='image',              # This links it to the field above
        processors=[ResizeToFill(300, 200)],
        format='WEBP',
        options={'quality': 80}
    )


    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.title or f"{self.media_type.capitalize()} Item"

    from urllib.parse import urlparse, parse_qs

    @property
    def youtube_id(self):
        if not self.video_url:
            return None

        parsed = urlparse(self.video_url)

        # youtube.com/watch?v=ID
        if parsed.hostname in ("www.youtube.com", "youtube.com"):
            if parsed.path == "/watch":
                return parse_qs(parsed.query).get("v", [None])[0]

            # youtube.com/embed/ID or /shorts/ID
            if parsed.path.startswith(("/embed/", "/shorts/")):
                return parsed.path.split("/")[2]

        # youtu.be/ID
        if parsed.hostname == "youtu.be":
            return parsed.path.lstrip("/")

        return None

    @property
    def thumbnail_safe(self):
        """Checks if thumbnail exists without crashing the template."""
        try:
            # Check if field has a value and the physical file exists
            if self.thumbnail and os.path.exists(self.thumbnail.path):
                return self.thumbnail.url
            return None
        except (ValueError, FileNotFoundError):
            return None

    @property
    def image_safe(self):
        """Checks if main image exists without crashing the template."""
        try:
            if self.image and os.path.exists(self.image.path):
                return self.image.url
            return None
        except (ValueError, FileNotFoundError):
            return None

class CashMemo(models.Model):
    officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        editable=False  
    )
    date = models.DateField(default=timezone.now)

    opening_cash = models.DecimalField(max_digits=10, decimal_places=2)
    closing_cash = models.DecimalField(
        max_digits=10, decimal_places=2,
        blank=True, null=True
    )
    is_closed = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ("officer", "date")
        ordering = ['-date']

    def balance_difference(self):
        if self.closing_cash is not None:
            return self.closing_cash - self.opening_cash
        return None

    def __str__(self):
        return f"{self.date} - {self.officer}"



from django.db import models
from django.conf import settings

class Scheme(models.Model):
    CASTE_CHOICES = [
        ("general", "General"),
        ("sc", "SC"),
        ("st", "ST"),
        ("obc", "OBC"),
        ("all", "All Castes"),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    castes = models.CharField(max_length=100, help_text="Comma-separated values")
    document = models.FileField(upload_to="schemes/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Linked via EnrollmentDetail
    enrolled_farmers = models.ManyToManyField(
        settings.AUTH_USER_MODEL, 
        through='EnrollmentDetail', 
        related_name='enrolled_schemes', 
        blank=True
    )

    def __str__(self):
        return self.title


class FieldVisit(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    officer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    visit_date = models.DateField()
    visit_time = models.TimeField()
    purpose = models.TextField()
    
    class Meta:
        ordering = ['visit_date', 'visit_time']

    def __str__(self):
        return f"{self.officer} -{self.purpose}- {self.visit_date}"
    
class EnrollmentDetail(models.Model):
    scheme = models.ForeignKey(Scheme, on_delete=models.CASCADE)
    farmer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    
    # Cost Fields matching your Excel structure
    seed_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fym_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    pandal_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    cultural_ops = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    pandal_subsidy = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    non_pandal_subsidy = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_subsidy = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        unique_together = ('scheme', 'farmer')

    

class WorkDiaryEntry(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()

    # Add null=True, blank=True to these fields
    time_from = models.TimeField(null=True, blank=True)
    time_to = models.TimeField(null=True, blank=True)

    place_from = models.CharField(max_length=100, default="HQ", null=True, blank=True)
    place_to = models.CharField(max_length=255, blank=True, null=True)

    distance_km = models.FloatField(blank=True, null=True)

    MODE_CHOICES = [
        ("Scooter", "Scooter"),
        ("Jeep", "Jeep"),
        ("Bus", "Bus"),
        ("Dept. vehicle", "Dept. vehicle"),
        ("NA", "NA"),
    ]
    mode_of_conveyance = models.CharField(max_length=20, choices=MODE_CHOICES, blank=True, null=True)

    work_done = models.TextField(null=True, blank=True)

    DAY_TYPE = [
        ("WORKING", "Working Day"),
        ("HOLIDAY", "Holiday"),
        ("CASUAL_LEAVE", "Casual Leave"),
    ]
    day_type = models.CharField(max_length=20, choices=DAY_TYPE, default="WORKING")

    created_at = models.DateTimeField(auto_now_add=True)

