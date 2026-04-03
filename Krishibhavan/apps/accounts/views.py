from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout,authenticate, login
from django.http import HttpResponseForbidden,HttpResponse
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.template.loader import render_to_string
from django.urls import reverse
import json
from .models import FarmerProfile
from django.db import transaction
from django.contrib.messages import get_messages
from apps.farmer.models import FarmerPlot
from django.db.models import Sum
from .utils import encrypt_data,decrypt_data
from allauth.account.views import LoginView
from django.urls import reverse_lazy
from django.utils.encoding import force_str
import re


User = get_user_model()

def login_view(request):
    if request.method == "POST":
        phone = request.POST.get("identifier", "").strip()
        pin = request.POST.get("password", "").strip()

        # Generic error to prevent enumeration
        generic_error = "Invalid phone number or PIN"

        def htmx_error(msg):
            response = HttpResponse(status=200)
            response["HX-Trigger"] = json.dumps({"loginError": msg})
            return response

        if not phone or len(pin) != 4:
            return htmx_error("Please enter a valid phone number and 4-digit PIN")

        # 1. Authenticate first (This handles hashing and timing)
        auth_user = authenticate(request, username=phone, password=pin)

        if auth_user:
            # 2. ONLY NOW check the role
            if hasattr(auth_user, 'role') and auth_user.role in ["officer", "sub_officer"]:
                # Log them out immediately if they hit the wrong portal
                return htmx_error("Please use the Officer Portal to login.")
            
            login(request, auth_user)
            
            response = HttpResponse(status=200)
            response["HX-Trigger"] = json.dumps({
                "loginSuccess": {
                    "url": reverse("farmer:home"),
                    "name": auth_user.first_name or "User"
                }
            })
            return response
        
        # 3. Fail silently with a generic message
        return htmx_error(generic_error)

    return render(request, "accounts/auth/login_page.html")



class OfficerLoginView(LoginView):
    template_name = "accounts/auth/officer_login.html"
    
    def get_success_url(self):
        # Force the URL to a real string immediately
        return str(reverse_lazy("officer:officer-home"))

    def form_valid(self, form):
        # This handles the actual login logic
        response = super().form_valid(form)
        
        if self.request.headers.get("HX-Request"):
            # Prepare data for JS "Success" modal
            # force_str ensures the proxy object is converted to a string
            success_data = {
                "loginSuccess": {
                    "url": self.get_success_url(),
                    "name": force_str(self.request.user.first_name) or "Officer"
                }
            }
            
            htmx_response = HttpResponse(status=200)
            htmx_response["HX-Trigger"] = json.dumps(success_data)
            return htmx_response
            
        return response


def account_redirect_view(request):
    if request.user.role in ["officer", "sub_officer"]:
        return redirect("officer:officer-home")
    return redirect("farmer:home")


# def register_view(request):
#     if request.method == "POST":
#         data = request.POST
        
#         def htmx_error(msg):
#             response = HttpResponse(status=200) 
#             response["HX-Trigger"] = json.dumps({"registrationError": msg})
#             return response

#         # 1. Identify the Role (Defaulting to citizen now)
#         role = data.get("user_role", "citizen")

#         # 2. Extract Common Data
#         email = data.get("email", "").strip()
#         first_name = data.get("first_name", "").strip() 
#         last_name = data.get("last_name", "").strip() 
#         phone = data.get("phone", "").strip()
#         pin = data.get("password", "")
#         confirm_pin = data.get("password1", "")

#         # 3. COMMON VALIDATION
#         # Name Validation
#         name_regex = r"^[a-zA-Z\s.]+$"
#         if not first_name or not re.match(name_regex, first_name) or len(first_name) < 2:
#             return htmx_error(f"{'Group' if role == 'group' else 'Full'} name is invalid.")

#         # --- EMAIL VALIDATION FIX ---
#         if not email or not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
#             return htmx_error("Enter a valid email address.")
        
#         # Check if email is already used
#         if User.objects.filter(email=email).exists():
#             return htmx_error("This email is already registered. Please login.")
#         # ----------------------------

#         # Phone & PIN Validation
#         if not phone.isdigit() or len(phone) != 10:
#             return htmx_error("Phone number must be 10 digits.")
        
#         if User.objects.filter(username=phone).exists():
#             return htmx_error("This phone number is already registered.")

#         if pin != confirm_pin or not pin.isdigit() or len(pin) != 4:
#             return htmx_error("PINs must match and be exactly 4 digits.")


#         # 4. ROLE-SPECIFIC EXTRACTION & VALIDATION
#         address = data.get("address", "").strip()
#         bank = data.get("bank_name", "").strip()
#         branch = data.get("branch", "").strip()
#         raw_acc = data.get("account_no", "").strip()
#         raw_ifsc = data.get("ifsc", "").strip()
        
#         encrypted_ifsc = None
#         encrypted_acc = None

#         # Group-specific checks (Citizens skip this entirely)
#         if role == "group":
#             if not address:
#                 return htmx_error("Group office address is required.")
#             if not last_name:
#                 return htmx_error("Secretary Name is required for groups.")
#             if not bank or not branch or not raw_acc or not raw_ifsc:
#                 return htmx_error("Complete bank details are required for subsidies.")
            
#             # Encrypt sensitive banking fields
#             encrypted_acc = encrypt_data(raw_acc)
#             encrypted_ifsc = encrypt_data(raw_ifsc)


#         # 5. DATABASE CREATION (Atomic)
#         try:
#             with transaction.atomic():
#                 # Both Citizen and Group get a core User account
#                 user = User.objects.create_user(
#                     username=phone,  # Using phone as login ID
#                     password=pin,
#                     email=email,
#                     first_name=first_name,
#                     last_name=last_name, 
#                     role=role 
#                 )

#                 # ONLY create the extended profile if it's a Group
#                 if role == "group":
#                     FarmerProfile.objects.create(
#                         user=user,
#                         phone=phone,
#                         address=address,
#                         bank_name=bank,
#                         branch=branch,
#                         ifsc_code=encrypted_ifsc,
#                         account_no=encrypted_acc,
#                         # Set farmer-specific fields to None/Defaults since we removed them
#                         house_number=None,
#                         caste=None,
#                         age=None, 
#                     )

#             # Success Response
#             response = HttpResponse(status=204)
#             response["HX-Trigger"] = json.dumps({"registrationSuccess": True})
#             return response

#         except Exception as e:
#             print(f"DEBUG ERROR: {e}") # Look at your terminal if this triggers
#             return htmx_error("Server error. Please try again.")

#     return render(request, "accounts/auth/register_page.html")

import json
import re
from django.db import transaction
from django.shortcuts import render
from django.http import HttpResponse
from django.urls import reverse
from django.contrib.auth import login
from django.contrib import messages
from django.utils.translation import gettext as _

# Import your models and encryption helper
# from .models import User, FarmerProfile
# from .utils import encrypt_data

def register_view(request):
    if request.method == "POST":
        data = request.POST
        
        def htmx_error(msg):
            response = HttpResponse(status=200) 
            response["HX-Trigger"] = json.dumps({"registrationError": msg})
            return response

        # 1. Role Identification
        allowed_roles = ["citizen", "group"]
        role = data.get("user_role", "citizen")
        if role not in allowed_roles:
            return htmx_error("Invalid registration type.")

        # 2. Data Extraction
        email = data.get("email", "").strip().lower()
        first_name = data.get("first_name", "").strip() 
        last_name = data.get("last_name", "").strip() if role == "group" else ""
        phone = data.get("phone", "").strip()
        pin = data.get("password", "")
        confirm_pin = data.get("password1", "")

        # 3. Basic Validation
        if not first_name or not re.match(r"^[a-zA-Z\s.]+$", first_name):
            return htmx_error(_("Name contains invalid characters."))

        if not re.match(r"^[6-9]\d{9}$", phone):
            return htmx_error(_("Enter a valid 10-digit phone number."))
        
        if User.objects.filter(username=phone).exists():
            return htmx_error(_("This phone number is already registered."))

        if pin != confirm_pin or len(pin) != 4:
            return htmx_error(_("PINs must match and be 4 digits."))

        # 4. Bank Data Handling (Groups Only)
        profile_data = {}
        if role == "group":
            raw_acc = data.get("account_no", "").strip()
            raw_ifsc = data.get("ifsc", "").strip()
            address = data.get("address", "").strip()
            bank = data.get("bank_name", "").strip()
            branch = data.get("branch", "").strip()

            if not all([address, bank, branch, raw_acc, raw_ifsc]):
                return htmx_error(_("Complete bank details are required for groups."))
            
            profile_data = {
                'address': address,
                'bank_name': bank,
                'branch': branch,
                'account_no': encrypt_data(raw_acc),
                'ifsc_code': encrypt_data(raw_ifsc),
            }

        # 5. ATOMIC CREATION & LOGIN
        try:
            with transaction.atomic():
                # Create the user
                user = User.objects.create_user(
                    username=phone,
                    password=pin,
                    email=email,
                    first_name=first_name,
                    last_name=last_name, 
                    role=role 
                )

                # Create the profile if necessary
                if role == "group":
                    FarmerProfile.objects.create(user=user, phone=phone, **profile_data)

                # --- THE FIX: MANUAL LOGIN ---
                # Specify the backend to avoid issues with Allauth/Multiple Backends
                login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                
                # Add a flash message for the Home page
                messages.success(request, _("Welcome! Your account has been created."))

            # 6. SUCCESS RESPONSE (Redirecting via JS trigger)
            response = HttpResponse(status=204)
            response["HX-Trigger"] = json.dumps({
                "registrationSuccess": {
                    "url": reverse("farmer:home") # Send them to the dashboard
                }
            })
            return response

        except Exception as e:
            # print(f"Error: {e}") # Debugging
            return htmx_error(_("A server error occurred. Please try again."))

    return render(request, "accounts/auth/register_page.html")

@login_required
def profile_view(request):
    # 1. Check for allowed roles (Farmer, Group, or Citizen)
    allowed_roles = ["farmer", "group", "citizen"]
    if request.user.role not in allowed_roles:
        return HttpResponseForbidden("Access denied: You do not have permission to view this page.")

    # 2. Handle the database lookup based on role
    # Since Citizens don't have a FarmerProfile, we handle the None case
    profile_data = None
    total_area=0
    masked_account = None
    decrypted_ifsc = None

    if request.user.role in ["farmer", "group"]:
        profile_data = get_object_or_404(FarmerProfile, user=request.user)
        
        # 1. Decrypt the data
        raw_account = decrypt_data(profile_data.account_no)
        decrypted_ifsc = decrypt_data(profile_data.ifsc_code)

        # 2. Mask the account number (e.g., ************1234)
        if raw_account and len(raw_account) > 4:
            masked_account = "*" * (len(raw_account) - 4) + raw_account[-4:]
        else:
            masked_account = raw_account # Fallback if number is too short
        
        total_area_data = FarmerPlot.objects.filter(farmer=request.user).aggregate(Sum('area'))
        total_area = total_area_data['area__sum'] or 0
    
    return render(request, "accounts/farmer_profile.html", {
        "profile_data": profile_data,
        "role": request.user.role,
        "total_area":total_area,
        "masked_account": masked_account,
        "decrypted_ifsc": decrypted_ifsc
    })
    
@login_required
@transaction.atomic
def edit_profile(request):
    user = request.user
    profile_data = None
    
    if user.role in ["farmer", "group"]:
        profile_data = get_object_or_404(FarmerProfile, user=user)

    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        
        # Helper for HTMX errors
        def htmx_error(msg):
            response = HttpResponse("")
            response["HX-Trigger"] = json.dumps({"profileUpdateError": {"value": msg}})
            return response

        if email and User.objects.exclude(id=user.id).filter(email=email).exists():
            return htmx_error("This email is already in use")

        try:
            # 1. Update User Model
            user.first_name = request.POST.get("first_name", "").strip()
            user.last_name = request.POST.get("last_name", "").strip()
            user.email = email
            user.save()

            # 2. Update Profile Model (Farmer/Group specific)
            if profile_data:
                profile_data.address = request.POST.get("address", "").strip()
                profile_data.caste = request.POST.get("caste")
                profile_data.gender = request.POST.get("gender")
                # profile_data.aadhaar_no = request.POST.get("aadhaar_no", "").strip() 
                
                # Safe integer conversion for Age
                age_val = request.POST.get("age")
                if age_val:
                    try:
                        profile_data.age = int(age_val)
                    except ValueError:
                        pass # Or return htmx_error("Invalid age format")

                profile_data.save()

            response = HttpResponse("")
            response["HX-Trigger"] = "profileUpdateSuccess"
            return response

        except Exception as e:
            print(f"Update Error: {e}") # Log it for debugging
            return htmx_error("Failed to update profile.")

    return render(request, "accounts/edit_profile.html", {
        "profile_data": profile_data
    })


def logout_view(request):
    # 1. Clear any existing messages in the queue (including Allauth's)
    storage = get_messages(request)
    for _ in storage:
        pass
    
    # 2. Mark storage as used so they don't carry over to the next request
    storage.used = True
    
    logout(request)

    return redirect('farmer:home')