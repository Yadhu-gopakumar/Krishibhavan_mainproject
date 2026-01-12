from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout,authenticate, login
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.contrib.auth import get_user_model

from .models import FarmerProfile

User = get_user_model()
def login_view(request):
    if request.method == "POST":
        phone = request.POST.get("phone")
        pin = request.POST.get("password")

        if not phone or not pin or len(pin) != 4:
            messages.error(request, "Enter valid phone number and 4-digit PIN")
            return render(request, "accounts/login_page.html")

        try:
            user_obj = User.objects.get(username=phone)
        except User.DoesNotExist:
            messages.error(request, "Invalid phone number or PIN")
            return render(request, "accounts/login_page.html")

        user = authenticate(
            request,
            username=user_obj.username,
            password=pin
        )

        if user is not None:
            login(request, user)
            if user.role == "farmer":
                return redirect("farmer:home")
            return redirect("/admin/")

        messages.error(request, "Invalid phone number or PIN")

    return render(request, "accounts/login_page.html")

def register_view(request):
    if request.method == "POST":
        data = request.POST

        pin = data.get("password")
        confirm_pin = data.get("password1")

        if not pin or not confirm_pin:
            messages.error(request, "PIN is required")
            return render(request, "accounts/register_page.html")

        if pin != confirm_pin:
            messages.error(request, "PINs do not match")
            return render(request, "accounts/register_page.html")

        if not pin.isdigit() or len(pin) != 4:
            messages.error(request, "PIN must be exactly 4 digits")
            return render(request, "accounts/register_page.html")

        if FarmerProfile.objects.filter(phone=data["phone"]).exists():
            messages.error(request, "Phone already registered")
            return render(request, "accounts/register_page.html")

        user = User.objects.create_user(
            username=data["phone"],
            password=pin,
            email=data.get("email"),
            first_name=data.get("first_name"),
            last_name=data.get("last_name"),
            role="farmer"
        )

        FarmerProfile.objects.create(
            user=user,
            phone=data.get("phone"),
            address=data.get("address"),
            house_number=data.get("house_number"),
            land_area=data.get("landarea"),
            caste=data.get("caste"),
            age=data.get("age"),
        )

        messages.success(request, "Registration successful. Please login.")
        return redirect("accounts:login")

    return render(request, "accounts/register_page.html")




@login_required
def profile_view(request, id):
    if request.user.role != "farmer":
        return HttpResponseForbidden("Access denied")
    return render(request, "accounts/profile.html")


def logout_view(request):
    logout(request)
    return redirect("accounts:login")
