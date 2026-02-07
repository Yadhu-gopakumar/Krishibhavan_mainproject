
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings



class User(AbstractUser):
    role = models.CharField(
        max_length=20,
        choices=[
            ("farmer", "Farmer"),
            ("group", "Agricultural Group/SHG"),
            ("citizen", "General Citizen"),
            ("sub_officer", "Sub Officer"),
            ("officer", "Officer"),
        ]
    )


class FarmerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, unique=True)
    address = models.TextField(null=True,blank=True)
    house_number = models.CharField(max_length=50,null=True,blank=True)
    land_area = models.DecimalField(max_digits=6, decimal_places=2,null=True,blank=True)
    caste = models.CharField(max_length=50,null=True,blank=True)
    age = models.PositiveIntegerField(null=True,blank=True)
   # Bank Details (Stored as Encrypted Strings)
    bank_name = models.CharField(max_length=100, null=True, blank=True)
    branch = models.CharField(max_length=100, null=True, blank=True)
    ifsc_code = models.CharField(max_length=50, null=True, blank=True)
    account_no = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.user.username
