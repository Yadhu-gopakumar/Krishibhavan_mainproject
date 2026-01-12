
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings



class User(AbstractUser):
    role = models.CharField(
        max_length=20,
        choices=[
            ("farmer", "Farmer"),
            ("sub_officer", "Sub Officer"),
            ("officer", "Officer"),
        ]
    )


class FarmerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, unique=True)
    address = models.TextField()
    house_number = models.CharField(max_length=50)
    land_area = models.DecimalField(max_digits=6, decimal_places=2)
    caste = models.CharField(max_length=50)
    age = models.PositiveIntegerField()

    def __str__(self):
        return self.user.username
