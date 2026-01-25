from django.db import models

# Create your models here.
class EkartItem(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    crop_name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.IntegerField()
    unit = models.CharField(max_length=20)
    phone = models.CharField(max_length=15)
    location = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to="ekart/", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
