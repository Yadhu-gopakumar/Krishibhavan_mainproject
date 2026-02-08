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
import re
from apps.farmer.models import FarmerPlot
User = get_user_model()
from django.db.models import Sum
import json
from .utils import encrypt_data,decrypt_data



import json
from django.shortcuts import render
from django.urls import reverse
from django.http import HttpResponse
from django.contrib.auth import authenticate, login

def login_view(request):
    if request.method == "POST":
        # In your system, phone number is stored in the 'username' field
        phone = request.POST.get("identifier", "").strip()
        pin = request.POST.get("password", "").strip()

        def htmx_error(msg):
            response = HttpResponse(status=200)
            response["HX-Trigger"] = json.dumps({"loginError": msg})
            return response

        # 1. Basic Validation
        if not phone or len(pin) != 4:
            return htmx_error("Please enter a valid phone number and 4-digit PIN")

        # 2. Fetch User by Phone (username) and Verify Role
        try:
            user = User.objects.get(username=phone)
            
            # Reject if the user exists but is an officer
            if hasattr(user, 'role') and user.role != "farmer":
                return htmx_error("This login is for Farmers only. Officers please use the Officer Portal.")
                
        except User.DoesNotExist:
            return htmx_error("No account found with this phone number")

        # 3. Authentication
        auth_user = authenticate(request, username=phone, password=pin)

        if auth_user:
            login(request, auth_user)

            # SUCCESS: Redirect to farmer home
            response = HttpResponse(status=200)
            response["HX-Trigger"] = json.dumps({
                "loginSuccess": {
                    "url": reverse("farmer:home"),
                    "name": auth_user.first_name or "Farmer"
                }
            })
            return response
        
        return htmx_error("Incorrect PIN")

    return render(request, "accounts/auth/login_page.html")
# def login_view(request):
#     def htmx_error(msg):
#           response = HttpResponse(status=200) 
#           response["HX-Trigger"] = json.dumps({"registrationError": msg})
#           return response

#     if request.method == "POST":
#         identifier = request.POST.get("identifier", "").strip()
#         pin = request.POST.get("password", "").strip()

#         def htmx_error(msg):
#             response = HttpResponse(status=200)
#             response["HX-Trigger"] = json.dumps({"loginError": msg})
#             return response

#         if not identifier or len(pin) != 4:
#             return htmx_error("Please enter a valid identifier and 4-digit PIN")

#         try:
#             user = User.objects.get(email=identifier) if "@" in identifier else User.objects.get(username=identifier)
#         except User.DoesNotExist:
#             return htmx_error("Invalid credentials")

#         # Specific check for Farmers (using your business logic)
#         if "@" in identifier and user.role == "farmer":
#             return htmx_error("Farmers must login using phone number")

#         auth_user = authenticate(request, username=user.username, password=pin)

#         if auth_user:
#             login(request, auth_user)
        

#             # Determine Greeting based on Role
#             # Determine the target URL based on role
#             if auth_user.role in ["officer", "sub_officer"]:
#                 target_url = reverse("officer:officer-home")
#                 role_display = "Officer"
#             else:
#                 target_url = reverse("farmer:home")
#                 role_display = auth_user.first_name

#             # SUCCESS: Return a trigger with the URL and name
#             response = HttpResponse(status=200)
#             response["HX-Trigger"] = json.dumps({
#                 "loginSuccess": {
#                     "url": target_url,
#                     "name": role_display
#                 }
#             })
#             return response
        
#         return htmx_error("Invalid PIN")

#     return render(request, "accounts/auth/login_page.html")

from allauth.account.views import LoginView
from django.urls import reverse_lazy

# apps/accounts/views.py
import json
from allauth.account.views import LoginView
from django.urls import reverse_lazy
from django.http import HttpResponse
from django.utils.encoding import force_str

class OfficerLoginView(LoginView):
    template_name = "accounts/auth/officer_login.html"
    
    def get_success_url(self):
        # Force the URL to a real string immediately
        return str(reverse_lazy("officer:officer-home"))

    def form_valid(self, form):
        # This handles the actual login logic
        response = super().form_valid(form)
        
        if self.request.headers.get("HX-Request"):
            # Prepare data for your JS "Success" modal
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

from django.shortcuts import redirect

def account_redirect_view(request):
    if request.user.role in ["officer", "sub_officer"]:
        return redirect("officer:officer-home")
    return redirect("farmer:home")

# In your urls.py, you would use:
# path('officer/login/', views.OfficerLoginView.as_view(), name='officer_login'),
from django.db import transaction
from django.db import transaction
import re
import json
from django.http import HttpResponse

def register_view(request):
    if request.method == "POST":
        data = request.POST
        
        def htmx_error(msg):
            response = HttpResponse(status=200) 
            response["HX-Trigger"] = json.dumps({"registrationError": msg})
            return response

        # 1. Identify the Role
        role = data.get("user_role", "farmer")

        # 2. Extract Common Data
        email = data.get("email", "").strip()
        first_name = data.get("first_name", "").strip() 
        last_name = data.get("last_name", "").strip() # Secretary Name for groups
        phone = data.get("phone", "").strip()
        pin = data.get("password", "")
        confirm_pin = data.get("password1", "")

        # 3. COMMON VALIDATION
        name_regex = r"^[a-zA-Z\s.]+$"
        if not first_name or not re.match(name_regex, first_name) or len(first_name) < 2:
            return htmx_error(f"{'Group' if role == 'group' else 'First'} name is invalid.")

        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            return htmx_error("Enter a valid email address.")

        if not phone.isdigit() or len(phone) != 10:
            return htmx_error("Phone number must be 10 digits.")
        
        if User.objects.filter(username=phone).exists():
            return htmx_error("This phone number is already registered.")

        if pin != confirm_pin or not pin.isdigit() or len(pin) != 4:
            return htmx_error("PINs must match and be exactly 4 digits.")

        # 4. ROLE-SPECIFIC EXTRACTION & VALIDATION
        address = data.get("address", "").strip()
        
        # Initialize optional fields as None
        age_val = None
        house_num = None
        caste_val = "General"
        bank = None
        branch = None
        encrypted_ifsc = None
        encrypted_acc = None
        
        if role == "farmer":
            house_num = data.get("house_number", "").strip()
            caste_val = data.get("caste", "General")
            
            raw_acc = data.get("account_no", "").strip()
            raw_ifsc = data.get("ifsc", "").strip()
            bank = data.get("bank_name", "").strip()
            branch = data.get("branch", "").strip()
            # 2. Encrypt sensitive fields
            bank = data.get("bank_name", "").strip()
            branch = data.get("branch", "").strip()
            
            raw_acc = data.get("account_no", "").strip()
            raw_ifsc = data.get("ifsc", "").strip()
            
            # Encrypt
            encrypted_acc = encrypt_data(raw_acc)
            encrypted_ifsc = encrypt_data(raw_ifsc)

            if not address or not house_num:
                return htmx_error("Address and House Number are required.")
            try:
                age_val = int(data.get("age", 0))
                if age_val < 18: return htmx_error("Farmer must be 18+.")
            except ValueError:
                return htmx_error("Enter a valid age.")

        elif role == "group":
            if not address:
                return htmx_error("Group office address/location is required.")

        # 5. DATABASE CREATION (Atomic)
        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=phone,
                    password=pin,
                    email=email,
                    first_name=first_name,
                    last_name=last_name, 
                    role=role 

                )

                if role in ["farmer", "group"]:
                    FarmerProfile.objects.create(
                        user=user,
                        phone=phone,
                        address=address,
                        house_number=house_num, # Will be None for groups
                        caste=caste_val if role == "farmer" else None,
                        age=age_val,
                        bank_name=bank,
                        branch=branch,
                        ifsc_code=encrypted_ifsc,
                        account_no=encrypted_acc,
                    )

            response = HttpResponse(status=204)
            response["HX-Trigger"] = json.dumps({"registrationSuccess": True})
            return response

        except Exception as e:
            # For debugging, you can print(e) here
            print(f"DEBUG ERROR: {e}") # This shows the real error in your VS Code / Terminal
            return htmx_error("Server error. Please try again.")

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
def edit_profile(request):
    user = request.user
    # 1. Handle Profile Data lookup (None for Citizens)
    profile_data = None
    if user.role in ["farmer", "group"]:
        profile_data = get_object_or_404(FarmerProfile, user=user)

    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        
        def htmx_error(msg):
            response = HttpResponse("")
            response["HX-Trigger"] = json.dumps({"profileUpdateError": {"value": msg}})
            return response

        # 2. Email Conflict Check
        if email and User.objects.exclude(id=user.id).filter(email=email).exists():
            return htmx_error("This email is already in use")

        try:
            with transaction.atomic():
                # 3. Update Base User Info
                user.first_name = request.POST.get("first_name", "").strip()
                user.last_name = request.POST.get("last_name", "").strip()
                user.email = email
                user.save()

                # 4. Update Profile Info only if it exists
                if profile_data:
                    profile_data.address = request.POST.get("address", "").strip()
                    profile_data.house_number = request.POST.get("house_number", "").strip()
                    profile_data.caste = request.POST.get("caste")
                    
                    # Age is only for Farmers
                    if user.role == "farmer":
                        profile_data.age = request.POST.get("age")
                    
                    # Land area is for Farmers and Groups
                    profile_data.land_area = request.POST.get("landarea")
                    profile_data.save()

            response = HttpResponse("")
            response["HX-Trigger"] = "profileUpdateSuccess"
            return response

        except Exception as e:
            return htmx_error("Failed to update profile. Please check your inputs.")

    return render(request, "accounts/edit_profile.html", {
        "profile_data": profile_data
    })


def logout_view(request):
    storage = get_messages(request)
    
    for message in storage:
        pass 
    
    logout(request)

    return redirect('farmer:home') 