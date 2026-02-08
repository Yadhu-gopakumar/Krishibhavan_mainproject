from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render

# @login_required
# def officer_home(request):
#     if request.user.role not in ["officer", "subofficer"]:
#         return HttpResponseForbidden("Access denied")





from django.shortcuts import render
from django.contrib.auth.decorators import login_required
# accounts/views.py
from allauth.mfa.utils import is_mfa_enabled


from allauth.mfa.utils import is_mfa_enabled
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden

@login_required
def officer_home(request):
    if request.user.role not in ["officer", "subofficer"]:
        return HttpResponseForbidden("Access denied")

    # Check MFA
    # if not is_mfa_enabled(request.user):
    #     return redirect("mfa_activate_totp")
    #     # URL name provided by allauth.mfa

    return render(request, "officer/officer_home.html", {
        "mfa_enabled": True
    })
