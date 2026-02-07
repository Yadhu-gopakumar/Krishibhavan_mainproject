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
from django.contrib.messages import get_messages

User = get_user_model()

import json

def login_view(request):
    def htmx_error(msg):
          response = HttpResponse(status=200) # Keep 200 so HTMX processes the trigger
          response["HX-Trigger"] = json.dumps({"registrationError": msg})
          return response

    if request.method == "POST":
        identifier = request.POST.get("identifier", "").strip()
        pin = request.POST.get("password", "").strip()

        # Helper to send errors via HTMX trigger
        def htmx_error(msg):
            response = HttpResponse(status=200)
            response["HX-Trigger"] = json.dumps({"loginError": msg})
            return response

        if not identifier or len(pin) != 4:
            return htmx_error("Please enter a valid identifier and 4-digit PIN")

        try:
            user = User.objects.get(email=identifier) if "@" in identifier else User.objects.get(username=identifier)
        except User.DoesNotExist:
            return htmx_error("Invalid credentials")

        # Specific check for Farmers (using your business logic)
        if "@" in identifier and user.role == "farmer":
            return htmx_error("Farmers must login using phone number")

        auth_user = authenticate(request, username=user.username, password=pin)

        if auth_user:
            login(request, auth_user)
        

            # Determine Greeting based on Role
            # Determine the target URL based on role
            if auth_user.role in ["officer", "sub_officer"]:
                target_url = reverse("officer:officer-home")
                role_display = "Officer"
            else:
                target_url = reverse("farmer:home")
                role_display = auth_user.first_name

            # SUCCESS: Return a trigger with the URL and name
            response = HttpResponse(status=200)
            response["HX-Trigger"] = json.dumps({
                "loginSuccess": {
                    "url": target_url,
                    "name": role_display
                }
            })
            return response
        
        return htmx_error("Invalid PIN")

    return render(request, "accounts/auth/login_page.html")
# def login_view(request):
#     if request.session.pop("registration_success", False):
#         messages.success(request, "Registration successful. Please login.")

#     if request.method == "POST":
#         identifier = request.POST.get("identifier", "").strip()
#         pin = request.POST.get("password", "").strip()

#         if not identifier or not pin or len(pin) != 4:
#             messages.error(request, "Enter valid phone/email and 4-digit PIN")
#             return redirect("accounts:login")

#         try:
#             # Fetch user by identifier
#             if "@" in identifier:
#                 user = User.objects.get(email=identifier)
#             else:
#                 user = User.objects.get(username=identifier)

#         except User.DoesNotExist:
#             messages.error(request, "Invalid credentials")
#             return redirect("accounts:login")

#         if "@" in identifier and user.role == "farmer":
#             messages.error(
#                 request,
#                 "Farmers must login using phone number"
#             )
#             return redirect("accounts:login")

#         # Authenticate with username + PIN
#         auth_user = authenticate(
#             request,
#             username=user.username,
#             password=pin
#         )

#         if auth_user is None:
#             messages.error(request, "Invalid credentials")
#             return redirect("accounts:login")

#         login(request, auth_user)
       
#         # Redirect by role
#         if auth_user.role in ["officer", "sub_officer"]:
#             return redirect("/officer/")

#         messages.success(request, "Login successful")
#         return redirect("farmer:home")

#     return render(request, "accounts/auth/login_page.html")



# def register_view(request):
#     if request.method == "POST":
#         data = request.POST
#         pin = data.get("password", "")
#         confirm_pin = data.get("password1", "")

#         def htmx_error(msg):
#             response = HttpResponse("")
#             response["HX-Trigger"] = json.dumps({
#                 "registrationError": msg
#             })
#             return response

#         if not pin or not confirm_pin:
#             return htmx_error("PIN is required")

#         if pin != confirm_pin:
#             return htmx_error("PINs do not match")

#         if not pin.isdigit():
#             return htmx_error("PIN must contain only numbers")

#         if len(pin) != 4:
#             return htmx_error("PIN must be exactly 4 digits")

#         if FarmerProfile.objects.filter(phone=data.get("phone")).exists():
#             return htmx_error("Phone number already registered")

#         # CREATE USER
#         user = User.objects.create_user(
#             username=data.get("phone"),
#             password=pin,
#             email=data.get("email"),
#             first_name=data.get("first_name"),
#             last_name=data.get("last_name"),
#             role="farmer"
#         )

#         FarmerProfile.objects.create(
#             user=user,
#             phone=data.get("phone"),
#             address=data.get("address"),
#             house_number=data.get("house_number"),
#             land_area=data.get("landarea"),
#             caste=data.get("caste"),
#             age=data.get("age"),
#         )

    
#         # SUCCESS: Return an empty response with a custom trigger
#         response = HttpResponse(status=204) # 204 means "No Content" - HTMX will do nothing to the UI
#         response["HX-Trigger"] = json.dumps({"registrationSuccess": True})
#         return response


#     return render(request, "accounts/auth/register_page.html")
import json
import re
from django.http import HttpResponse
from django.shortcuts import render
# Ensure you import your models
# from .models import FarmerProfile 

def register_view(request):
    if request.method == "POST":
        data = request.POST
        
        # 1. Helper for HTMX Errors
        def htmx_error(msg):
            response = HttpResponse(status=200) # Keep 200 so HTMX processes the trigger
            response["HX-Trigger"] = json.dumps({"registrationError": msg})
            return response

        # 2. Extract Data
        email = data.get("email", "").strip()
        first_name = data.get("first_name", "").strip()
        last_name = data.get("last_name", "").strip()
        phone = data.get("phone", "").strip()
        address = data.get("address", "").strip()
        house_number = data.get("house_number", "").strip()
        land_area = data.get("landarea", "")
        caste = data.get("caste", "")
        age = data.get("age", "")
        pin = data.get("password", "")
        confirm_pin = data.get("password1", "")

        # 3. VALIDATION LOGIC
        
        # --- Name Validation ---
        name_regex = r"^[a-zA-Z\s.]+$"

        # First Name (Required: min 2 chars, letters only)
        if not first_name or not re.match(name_regex, first_name) or len(first_name) < 2:
            return htmx_error("First name must be at least 2 letters (no numbers).")

        # Last Name (Optional: if provided, must be letters only)
        if last_name: # Only check if the user actually typed something
            if not re.match(name_regex, last_name):
                return htmx_error("Last name should only contain letters.")
        
        # --- Email Validation ---
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, email):
            return htmx_error("Enter a valid email address.")

        # --- Phone Validation (Indian Standard 10-digit) ---
        if not phone.isdigit() or len(phone) != 10:
            return htmx_error("Phone number must be exactly 10 digits.")
        
        if User.objects.filter(username=phone).exists():
            return htmx_error("This phone number is already registered.")

        # --- House Number & Address ---
        if not house_number or not address:
            return htmx_error("Address and House Number are required.")

        # --- Land Area Validation (Numeric & Positive) ---
        try:
            land_val = float(land_area)
            if land_val <= 0:
                return htmx_error("Land area must be greater than 0.")
        except ValueError:
            return htmx_error("Enter a valid number for land area.")

        # --- Age Validation ---
        try:
            age_val = int(age)
            if age_val < 18 or age_val > 120:
                return htmx_error("Farmer must be at least 18 years old.")
        except ValueError:
            return htmx_error("Enter a valid age.")

        # --- PIN Validation (Already have your logic) ---
        if pin != confirm_pin:
            return htmx_error("PINs do not match.")
        if not pin.isdigit() or len(pin) != 4:
            return htmx_error("PIN must be exactly 4 digits.")

        # 4. DATABASE CREATION
        try:
            user = User.objects.create_user(
                username=phone,
                password=pin,
                email=email,
                first_name=first_name,
                last_name=last_name,
                role="farmer"
            )
            user.save()

            FarmerProfile.objects.create(
                user=user,
                phone=phone,
                address=address,
                house_number=house_number,
                land_area=land_val,
                caste=caste,
                age=age_val,
            )

            
            response = HttpResponse(status=204)
            response["HX-Trigger"] = json.dumps({"registrationSuccess": True})
            return response

        except Exception as e:
            return htmx_error("An error occurred during registration. Please try again.")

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
    storage = get_messages(request)
    
    for message in storage:
        pass 
    
    logout(request)

    return redirect('farmer:home') 