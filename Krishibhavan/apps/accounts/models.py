import barcode
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings
from barcode.writer import ImageWriter
from io import BytesIO
from django.core.files import File
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    role = models.CharField(
        max_length=20,
            choices=[
            ("farmer", _("Farmer")),
            ("group", _("Agricultural Group/SHG")),
            ("citizen", _("General Citizen")),
            ("sub_officer", _("Sub Officer")),
            ("officer", _("Officer")),
        ]
    )
    

class FarmerProfile(models.Model):
    GENDER_CHOICES = [
        ('M', _('Male')),   
        ('F', _('Female')),
        ('O', _('Other')),
    ]
    CASTE_CHOICES = [
        ('General', _('General')),
        ('OBC', _('OBC')),
        ('SC', _('SC')),
        ('ST', _('ST')),
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, unique=True)
    address = models.TextField(null=True,blank=True)
    house_number = models.CharField(max_length=50,null=True,blank=True)
    caste = models.CharField(max_length=20, choices=CASTE_CHOICES) 
    age = models.PositiveIntegerField(null=True,blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True, blank=True)
    
   # Bank Details (Stored as Encrypted Strings)
    bank_name = models.CharField(max_length=100, null=True, blank=True)
    branch = models.CharField(max_length=100, null=True, blank=True)
    ifsc_code = models.CharField(max_length=100, null=True, blank=True)
    account_no = models.CharField(max_length=100, null=True, blank=True)
    barcode_image = models.ImageField(upload_to='barcodes/', blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.barcode_image and self.phone:
            barcode_data = str(self.phone)
            COD128 = barcode.get_barcode_class('code128')
            rv = BytesIO()

            options = {
                'module_width': 0.2,
                'module_height': 7.0,
                'quiet_zone': 1.5,
                'write_text': False,
            }

            code = COD128(barcode_data, writer=ImageWriter())
            code.write(rv, options=options)

            filename = f'barcode_{self.user.username}.png'
            self.barcode_image.save(filename, File(rv), save=False)

        super().save(*args, **kwargs)

    def save(self, *args, **kwargs):
        if not self.barcode_image and self.phone:
            try:
                barcode_data = str(self.phone)
                COD128 = barcode.get_barcode_class('code128')
                rv = BytesIO()

                options = {
                    'module_width': 0.2,
                    'module_height': 7.0,
                    'quiet_zone': 1.5,
                    'write_text': False,
                }

                # Use the ImageWriter we just uncommented
                code = COD128(barcode_data, writer=ImageWriter())
                code.write(rv, options=options)
                
                # Rewind the buffer to the beginning so Django can read it
                rv.seek(0)

                filename = f'barcode_{self.user.username}.png'
                # Use save=False here to prevent an infinite recursion loop
                self.barcode_image.save(filename, File(rv), save=False)
            except Exception as e:
                print(f"Barcode generation failed: {e}")

        super().save(*args, **kwargs)

    @property
    def barcode_safe(self):
        """Safe access to barcode image to prevent FileNotFoundError."""
        import os
        try:
            if self.barcode_image and os.path.exists(self.barcode_image.path):
                return self.barcode_image.url
        except (ValueError, FileNotFoundError):
            pass
        return None

    @property
    def masked_account(self):
        if self.account_no and len(self.account_no) > 4:
            return f"****{self.account_no[-4:]}"
        return self.account_no

    def __str__(self):
        return self.user.username


class FarmerUser(User):
    class Meta:
        proxy = True 
        verbose_name = 'Farmer Login'
        verbose_name_plural = 'Farmer Logins'

class StaffUser(User):
    class Meta:
        proxy = True
        verbose_name = 'Staff/Admin Login'
        verbose_name_plural = 'Staff/Admin Logins'