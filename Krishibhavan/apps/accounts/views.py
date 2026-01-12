from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout,authenticate, login
from django.http import HttpResponseForbidden,HttpResponse
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.template.loader import render_to_string
from django.urls import reverse
import json
from django.http import HttpResponse
from .models import FarmerProfile

User = get_user_model()


def login_view(request):
    if request.method == "POST":
        phone = request.POST.get("phone", "")
        pin = request.POST.get("password", "")

        def htmx_error(msg):
            response = HttpResponse("")
            response["HX-Trigger"] = json.dumps({
                "loginError": {
                    "value": msg
                }
            })
            return response

        if not phone or not pin or len(pin) != 4:
            return htmx_error("Enter valid phone number and 4-digit PIN")

        try:
            user_obj = User.objects.get(username=phone)
        except User.DoesNotExist:
            return htmx_error("Invalid phone number or PIN")

        user = authenticate(
            request,
            username=user_obj.username,
            password=pin
        )

        if user is None:
            return htmx_error("Invalid phone number or PIN")

        login(request, user)

        # Role-based redirect
        redirect_url = (
            reverse("farmer:home")
            if user.role == "farmer"
            else reverse("farmer:home") 
        )

        response = HttpResponse("")
        response["HX-Redirect"] = redirect_url
        response["HX-Trigger"] = "loginSuccess"
        return response

    return render(request, "accounts/login_page.html")


def register_view(request):
    if request.method == "POST":
        data = request.POST
        pin = data.get("password", "")
        confirm_pin = data.get("password1", "")

        def htmx_error(msg):
            response = HttpResponse("")
            response["HX-Trigger"] = json.dumps({
                "registrationError": msg
            })
            return response

        if not pin or not confirm_pin:
            return htmx_error("PIN is required")

        if pin != confirm_pin:
            return htmx_error("PINs do not match")

        if not pin.isdigit():
            return htmx_error("PIN must contain only numbers")

        if len(pin) != 4:
            return htmx_error("PIN must be exactly 4 digits")

        if FarmerProfile.objects.filter(phone=data.get("phone")).exists():
            return htmx_error("Phone number already registered")

        # CREATE USER
        user = User.objects.create_user(
            username=data.get("phone"),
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

        # SUCCESS
        response = HttpResponse("")
        response["HX-Trigger"] = "registrationSuccess"
        return response

    return render(request, "accounts/register_page.html")


@login_required
def profile_view(request, id):
    if request.user.role != "farmer":
        return HttpResponseForbidden("Access denied")
    return render(request, "accounts/profile.html")


def logout_view(request):
    logout(request)
    return redirect("farmer:home")
