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


    def generate_barcode(self, save_to_db=True):
        """Generates a barcode image based on the phone number."""
        if not self.phone:
            return False
        try:
            COD128 = barcode.get_barcode_class('code128')
            rv = BytesIO()
            options = {
                'module_width': 0.2,
                'module_height': 7.0,
                'quiet_zone': 1.5,
                'write_text': False,
            }
            code = COD128(str(self.phone), writer=ImageWriter())
            code.write(rv, options=options)
            rv.seek(0)

            filename = f'barcode_{self.user.username}.png'
            # save=False prevents the save() method from calling itself
            self.barcode_image.save(filename, File(rv), save=save_to_db)
            return True
        except Exception as e:
            print(f"Barcode generation failed: {e}")
            return False

    def save(self, *args, **kwargs):
        # 1. Save the basic data first
        super().save(*args, **kwargs)
        
        # 2. If barcode is missing, generate it now
        # We call it with save_to_db=True here because it's the final step
        if not self.barcode_image and self.phone:
            self.generate_barcode(save_to_db=True)

    @property
    def barcode_safe_path(self):
        """Returns absolute path for WeasyPrint PDF generation."""
        if self.barcode_image and os.path.exists(self.barcode_image.path):
            return self.barcode_image.path
        return None

    @property
    def decrypted_account(self):
        if not self.account_no:
            return ""
        try:
            from apps.accounts.utils import decrypt_data 
            return decrypt_data(self.account_no)
        except Exception:
            return "" # Return empty instead of "Error" to keep the form clean

    @property
    def decrypted_ifsc(self):
        if not self.ifsc_code:
            return ""
        try:
            from apps.accounts.utils import decrypt_data
            return decrypt_data(self.ifsc_code)
        except Exception:
            return ""

    @property
    def masked_account(self):
        """Masks the account number: ****5678"""
        acc = self.decrypted_account
        if acc and len(acc) > 4:
            return f"****{acc[-4:]}"
        return acc

    def __str__(self):
        return f"{self.user.username} - {self.phone}"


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