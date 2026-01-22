from django.db import models
from django.contrib.auth.models import User
from django.conf import settings


class Notification(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    pdf = models.FileField(upload_to="notifications/pdfs/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class GalleryImage(models.Model):
    title = models.CharField(max_length=150, blank=True)
    image = models.ImageField(upload_to="gallery/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title or "Gallery Image"



class CashMemo(models.Model):
    officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        editable=False  
    )
    date = models.DateField(auto_now_add=True)

    opening_cash = models.DecimalField(max_digits=10, decimal_places=2)
    closing_cash = models.DecimalField(
        max_digits=10, decimal_places=2,
        blank=True, null=True
    )

    class Meta:
        unique_together = ("officer", "date")

    def balance_difference(self):
        if self.closing_cash is not None:
            return self.closing_cash - self.opening_cash
        return None

    def __str__(self):
        return f"{self.date} - {self.officer}"
