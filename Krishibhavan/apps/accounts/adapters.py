# from allauth.account.adapter import DefaultAccountAdapter
# from allauth.mfa.utils import is_mfa_enabled
# from django.urls import reverse

# class AccountAdapter(DefaultAccountAdapter):
#     def get_login_redirect_url(self, request):
#         user = request.user
        
#         # 1. Identify the Officer
#         if hasattr(user, 'role') and user.role in ["officer", "sub_officer"]:
            
#             # 2. If 2FA is NOT enabled, force setup
#             if not is_mfa_enabled(user):
#                 return reverse("mfa_activate_totp")
            
#             # 3. If 2FA IS already enabled, go to Dashboard
#             # (Allauth automatically inserts the OTP page BEFORE this)
#             return reverse("officer:officer-home")
            
#         return reverse("farmer:home")

from django.urls import reverse
from allauth.account.adapter import DefaultAccountAdapter
from allauth.mfa.adapter import DefaultMFAAdapter
from allauth.mfa.utils import is_mfa_enabled


class AccountAdapter(DefaultAccountAdapter):

    def get_login_redirect_url(self, request):
        user = request.user
        role = getattr(user, "role", None)

        # Officer & Subofficer
        if role in ["officer", "subofficer"]:

            # If MFA not enabled → force activation
            if not is_mfa_enabled(user):
                return reverse("mfa_activate_totp")

            # If enabled → normal officer home
            return reverse("officer:officer-home")

        # Farmer
        if role == "farmer":
            return reverse("farmer:home")

        # Fallback
        return reverse("account_login")


class MyMFAAdapter(DefaultMFAAdapter):

    def get_mfa_redirect_url(self, request):
        return self._role_redirect(request)

    def get_mfa_index_redirect_url(self, request):
        # This is the important one
        return self._role_redirect(request)

    def _role_redirect(self, request):
        user = request.user
        role = getattr(user, "role", None)

        if role in ["officer", "subofficer"]:
            return reverse("officer:officer-home")

        if role == "farmer":
            return reverse("farmer:home")

        return reverse("account_login")
    