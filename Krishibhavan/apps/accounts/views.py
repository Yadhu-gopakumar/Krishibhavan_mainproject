from django.shortcuts import render, redirect,get_object_or_404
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
from django.db import transaction


User = get_user_model()


def login_view(request):
    if request.method == "POST":
        identifier = request.POST.get("identifier", "").strip()
        pin = request.POST.get("password", "").strip()

        if not identifier or not pin or len(pin) != 4:
            messages.error(request, "Enter valid phone/email and 4-digit PIN")
            return redirect("accounts:login")

        try:
            # Fetch user by identifier
            if "@" in identifier:
                user = User.objects.get(email=identifier)
            else:
                user = User.objects.get(username=identifier)

        except User.DoesNotExist:
            messages.error(request, "Invalid credentials")
            return redirect("accounts:login")

        if "@" in identifier and user.role == "farmer":
            messages.error(
                request,
                "Farmers must login using phone number"
            )
            return redirect("accounts:login")

        # Authenticate with username + PIN
        auth_user = authenticate(
            request,
            username=user.username,
            password=pin
        )

        if auth_user is None:
            messages.error(request, "Invalid credentials")
            return redirect("accounts:login")

        login(request, auth_user)
       
        # Redirect by role
        if auth_user.role in ["officer", "sub_officer"]:
            return redirect("/officer/")

        messages.success(request, "Login successful")
        return redirect("farmer:home")

    return render(request, "accounts/auth/login_page.html")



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

    return render(request, "accounts/auth/register_page.html")


@login_required
def profile_view(request):
    if request.user.role != "farmer":
        return HttpResponseForbidden("Access denied")

    profile_data = get_object_or_404(FarmerProfile, user=request.user)
    return render(request, "accounts/farmer_profile.html", {
        "profile_data": profile_data
    })

@login_required
def edit_profile(request):
    if request.user.role != "farmer":
        return HttpResponseForbidden("Access denied")

    profile_data = get_object_or_404(FarmerProfile, user=request.user)

    if request.method == "POST":
        email = request.POST.get("email", "").strip()

        if email and User.objects.exclude(id=request.user.id).filter(email=email).exists():
            response = HttpResponse("")
            response["HX-Trigger"] = json.dumps({
                "profileUpdateError": {
                    "value": "This email is already in use"
                }
            })
            return response

        request.user.first_name = request.POST.get("first_name", "").strip()
        request.user.last_name = request.POST.get("last_name", "").strip()
        request.user.email = email
        request.user.save()

        profile_data.address = request.POST.get("address", "").strip()
        profile_data.house_number = request.POST.get("house_number", "").strip()
        profile_data.land_area = request.POST.get("landarea")
        profile_data.caste = request.POST.get("caste")
        profile_data.age = request.POST.get("age")
        profile_data.save()

        response = HttpResponse("")
        response["HX-Trigger"] = "profileUpdateSuccess"
        return response

    return render(request, "accounts/edit_profile.html", {
        "profile_data": profile_data
    })



def logout_view(request):
    logout(request)
    return redirect("farmer:home")
