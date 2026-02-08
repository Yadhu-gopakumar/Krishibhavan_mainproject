from allauth.account.adapter import DefaultAccountAdapter
from allauth.mfa.utils import is_mfa_enabled
from django.urls import reverse

class AccountAdapter(DefaultAccountAdapter):
    def get_login_redirect_url(self, request):
        user = request.user
        
        # 1. Identify the Officer
        if hasattr(user, 'role') and user.role in ["officer", "sub_officer"]:
            
            # 2. If 2FA is NOT enabled, force setup
            if not is_mfa_enabled(user):
                return reverse("mfa_activate_totp")
            
            # 3. If 2FA IS already enabled, go to Dashboard
            # (Allauth automatically inserts the OTP page BEFORE this)
            return reverse("officer:officer-home")
            
        return reverse("farmer:home")