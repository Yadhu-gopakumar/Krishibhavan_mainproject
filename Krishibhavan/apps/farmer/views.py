from django.shortcuts import render, get_object_or_404
import time
from datetime import date
from weasyprint import HTML
from django.contrib.auth.decorators import login_required
from apps.accounts.models import FarmerProfile
from django.template.loader import render_to_string
from django.http import HttpResponse


# Create your views here.
def farmer_home(request):


    return render(request,"pages/homepage.html")

def market_rates(request):
    time.sleep(1.5)  # ⏳ delay in seconds
    return render(request, "pages/market_rates.html")

def notifications(request):
    time.sleep(1.5)  # ⏳ delay in seconds
    return render(request, "pages/notifications.html")

@login_required
def application_form(request):
    profile = get_object_or_404(
        FarmerProfile,
        user=request.user
    )

    return render(
        request,
        "pages/application_form.html",
        {
            "profile": profile,
            "today": date.today()
        }
    )

def application_form_pdf(request):
    profile = get_object_or_404(
        FarmerProfile,
        user=request.user
    )

    html_string = render_to_string(
        "pages/application_form.html",
        {
            "profile": profile,
            "today": date.today()
        }
    )

    pdf = HTML(string=html_string).write_pdf()

    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = "attachment; filename=application_form.pdf"

    return response