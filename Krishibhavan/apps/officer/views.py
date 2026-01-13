from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render

@login_required
def officer_home(request):
    if request.user.role not in ["officer", "subofficer"]:
        return HttpResponseForbidden("Access denied")

    return render(request, "officer/officer_home.html")
