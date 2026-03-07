
import pandas as pd
from django.contrib import admin, messages
from django.urls import path, reverse
from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password
from django.db import transaction
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserCreationForm
from django import forms
from cryptography.fernet import Fernet
from django.conf import settings

from .models import User, FarmerProfile, FarmerUser, StaffUser 

# ---------------------------------------------------------
# INLINE PROFILE
# ---------------------------------------------------------
class FarmerProfileInline(admin.StackedInline):
    model = FarmerProfile
    can_delete = False
    verbose_name_plural = 'Additional Farmer Details'
    fk_name = 'user'
    fields = (
        'address', 'house_number', 'caste', 'age',
        'bank_name', 'branch', 'ifsc_code', 'account_no', 'barcode_image'
    )
    readonly_fields = ('barcode_image',)

# ---------------------------------------------------------
# FORMS
# ---------------------------------------------------------
class StaffUserCreationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True, label="First Name")
    last_name = forms.CharField(max_length=30, required=True, label="Last Name")
    email = forms.EmailField(required=True, label="Staff Email", help_text="Used as the login Username")
    
    class Meta:
        model = StaffUser # Point to proxy
        fields = ("email", "first_name", "last_name", "role")

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data.get("email")
        
        if user.role in ['admin', 'officer', 'staff']: 
            user.is_staff = True
            if user.role == 'admin':
                user.is_superuser = True
                
        if commit:
            user.save()
        return user


class FarmerUserCreationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True, label="First Name")
    last_name = forms.CharField(max_length=30, required=True, label="Last Name")
    email = forms.EmailField(required=False, label="Email Address")
    phone = forms.CharField(max_length=15, label="Phone Number", help_text="Used as the Username")

    class Meta:
        model = FarmerUser # Point to proxy
        fields = ("role", "first_name", "last_name", "email", "phone")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'role' in self.fields:
            self.fields['role'].initial = 'farmer'
            self.fields['role'].widget = forms.HiddenInput()

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")
        if User.objects.filter(username=phone).exists():
            raise forms.ValidationError("A user with this phone number already exists.")
        return phone

    def clean_password1(self):
        password = self.cleaned_data.get("password1")
        if password and (len(password) != 4 or not password.isdigit()):
            raise forms.ValidationError("PIN must be exactly 4 digits.")
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data.get("phone")
        user.first_name = self.cleaned_data.get("first_name")
        user.last_name = self.cleaned_data.get("last_name")
        user.email = self.cleaned_data.get("email")
        if commit:
            user.save()
        return user
# ---------------------------------------------------------
# 1. FARMER LOGIN ADMIN
# ---------------------------------------------------------
@admin.register(FarmerUser)
class FarmerUserAdmin(BaseUserAdmin):
    add_form = FarmerUserCreationForm
    inlines = (FarmerProfileInline,)
    list_display = ("username", "first_name", "last_name", "role", "is_active")
    list_filter = ("is_active",)
    search_fields = ("username", "first_name", "last_name", "phone")
    
    # --- UI LAYOUTS ---
    # 1. The Add Page (Includes phone because it's in our Creation Form)
    add_fieldsets = (
        ("Farmer Identity & Security", {
            'classes': ('wide',),
            'fields': ('phone', 'first_name', 'last_name', 'email', 'password1', 'password2', 'role'),
        }),
    )
    
    # 2. The Edit Page (No 'phone' here! Phone is handled by the inline Profile below it)
    fieldsets = (
        ("Farmer Account Status", {
            'fields': ('username', 'first_name', 'last_name', 'email', 'role', 'is_active')
        }),
    )

    def add_view(self, request, form_url='', extra_context=None):
        # Bypasses the hardcoded User template to prevent render crashes
        return admin.ModelAdmin.add_view(self, request, form_url, extra_context)

    def get_inline_instances(self, request, obj=None):
        # Django's default User Admin hides inlines on the Add page. This forces it to show!
        return [inline(self.model, self.admin_site) for inline in self.inlines]

    # --- BEHAVIOR ---
    def get_queryset(self, request):
        return super().get_queryset(request).filter(role='farmer')

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        cipher_suite = Fernet(settings.ENCRYPTION_KEY)
        for instance in instances:
            if isinstance(instance, FarmerProfile):
                # Only sync phone if we are ADDING a new user (form has 'phone')
                if 'phone' in form.cleaned_data:
                    instance.phone = form.cleaned_data.get('phone')
                
                def encrypt_if_plain(val):
                    if not val: return ""
                    if str(val).startswith('gAAAA'): return val
                    return cipher_suite.encrypt(str(val).encode()).decode()

                instance.ifsc_code = encrypt_if_plain(instance.ifsc_code)
                instance.account_no = encrypt_if_plain(instance.account_no)
                instance.save()
        formset.save_m2m()

# ---------------------------------------------------------
# 2. STAFF LOGIN ADMIN
# ---------------------------------------------------------
@admin.register(StaffUser)
class StaffUserAdmin(BaseUserAdmin):
    add_form = StaffUserCreationForm
    list_display = ("username", "first_name", "last_name", "role", "is_staff")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("username", "email", "first_name")
    
    # --- UI LAYOUTS ---
    add_fieldsets = (
        ("Staff Identity", {
            'classes': ('wide',),
            'fields': ('first_name', 'last_name', 'email', 'role', 'password1', 'password2'),
        }),
    )
    
    fieldsets = (
        ("Staff Permissions", {
            'fields': ('username', 'first_name', 'last_name', 'email', 'role', 'is_staff', 'is_superuser', 'is_active')
        }),
    )

    def add_view(self, request, form_url='', extra_context=None):
        return admin.ModelAdmin.add_view(self, request, form_url, extra_context)

    def get_queryset(self, request):
        return super().get_queryset(request).exclude(role='farmer')


# ---------------------------------------------------------
# 3. FARMER PROFILE ADMIN (Bulk Upload)
# ---------------------------------------------------------
@admin.register(FarmerProfile)
class FarmerProfileAdmin(admin.ModelAdmin):

    list_display = ('get_first_name', 'phone', 'caste', 'age')
    search_fields = ('phone', 'user__username', 'user__first_name')

    def get_first_name(self, obj):
        return obj.user.first_name
    get_first_name.short_description = 'First Name'

    def add_view(self, request, form_url='', extra_context=None):
        # Redirect the "Add" button directly to the new Farmer Proxy model
        from django.urls import reverse
        return redirect(reverse('admin:accounts_farmeruser_add'))

    def get_urls(self):
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path('bulk-upload/', self.admin_site.admin_view(self.bulk_upload_view), name='farmerprofile_bulk_upload'),
        ]
        return custom_urls + urls

    def bulk_upload_view(self, request):
        if request.method == "POST":
            excel_file = request.FILES.get('excel_file')
            if excel_file:
                try:
                    cipher_suite = Fernet(settings.ENCRYPTION_KEY)
                    df = pd.read_excel(excel_file)
                    skipped_count = 0
                    created_count = 0

                    with transaction.atomic():
                        for index, row in df.iterrows():
                            raw_phone = str(row.get('phone', '')).strip()
                            phone_val = raw_phone.split('.')[0] 
                            
                            if not phone_val or phone_val.lower() == 'nan':
                                continue

                            if User.objects.filter(username=phone_val).exists() or \
                               FarmerProfile.objects.filter(phone=phone_val).exists():
                                skipped_count += 1
                                continue 

                            pin_val = str(row.get('pin', '1234')).strip().split('.')[0][:4]

                            user = User.objects.create(
                                username=phone_val,
                                first_name=row.get('first_name', ''),
                                last_name=row.get('last_name', ''),
                                email=row.get('email', ''),
                                role='farmer',
                                password=make_password(pin_val) 
                            )
                            
                            def encrypt_val(val):
                                if not val or str(val).lower() == 'nan': return ""
                                return cipher_suite.encrypt(str(val).encode()).decode()

                            FarmerProfile.objects.create(
                                user=user,
                                phone=phone_val,
                                caste=row.get('caste', ''),
                                age=row.get('age') if pd.notnull(row.get('age')) else None,
                                address=row.get('address', ''),
                                bank_name=row.get('bank_name'),
                                branch=row.get('branch'),
                                ifsc_code=encrypt_val(row.get('ifsc_code')),
                                account_no=encrypt_val(row.get('account_no'))
                            )
                            created_count += 1
                                        
                    msg = f"Successfully created {created_count} farmers."
                    if skipped_count > 0:
                        msg += f" Skipped {skipped_count} existing records."
                    self.message_user(request, msg, messages.SUCCESS)
                    return redirect("..")
                except Exception as e:
                    self.message_user(request, f"Error at row {index+2}: {e}", messages.ERROR)

        context = {
            **self.admin_site.each_context(request),
            'title': 'Bulk Upload Farmers',
            'opts': self.model._meta,
        }
        return render(request, "admin/bulk_upload_form.html", context)