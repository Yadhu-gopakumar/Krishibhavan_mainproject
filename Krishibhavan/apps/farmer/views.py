from datetime import date
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from .models import FarmerPlot, Crop
from django.views.decorators.http import require_http_methods
import datetime
import time
from weasyprint import HTML
from django.contrib.auth.decorators import login_required
from apps.accounts.models import FarmerProfile
from django.template.loader import render_to_string
from django.db.models import Q
from apps.officer.models import GalleryItem,Notification,Scheme


WARD_LIST = [
    (1, "മാന്തുരുത്തി (1)"),
    (2, "പാറയ്ക്കൽ (2)"),
    (3, "വള്ളിമല (3)"),
    (4, "കാവുന്നട (4)"),
    (5, "മൈലാടി (5)"),
    (6, "നിലമ്പാടിഞ്ഞ (6)"),
    (7, "ദേവഗിരി (7)"),
    (8, "നെടുമണ്ണി (8)"),
    (9, "മുളയംവേലി (9)"),
    (10, "അരണപ്പാറ (10)"),
    (11, "കുമ്പിക്കപ്പുഴ (11)"),
    (12, "ചാത്തൻപാറ (12)"),
    (13, "ചേലക്കൊമ്പ് (13)"),
    (14, "മുതിരമല (14)"),
    (15, "നെതല്ലൂർ (15)"),
]

LAND_TYPES = [
    ("garden", "പുരയിടം / തോട്ടം"),  # Garden Land
    ("wet", "നിലം / നനഭൂമി"),       # Wet Land / Paddy field
    ("dry", "മെട്ടഭൂമി / ഉണങ്ങിയ ഭൂമി"), # Dry Land
]
# Create your views here.
def farmer_home(request):
    images = GalleryItem.objects.filter(media_type='image').order_by('-uploaded_at')[:3]    
    return render(request, "pages/homepage.html", {
        "images": images 
    })


def market_rates(request):
    time.sleep(1.5)  # ⏳ delay in seconds
    return render(request, "pages/market_rates.html")


def notifications(request):

    notifications = Notification.objects.order_by("-created_at")

    return render(
        request,
        "pages/notifications.html",
        {
            "notifications": notifications
        }
    )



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

def my_crops(request):
    plots = FarmerPlot.objects.filter(farmer=request.user).prefetch_related("crops")

    return render(request, "pages/my_crops.html",{"plots":plots})

def add_crop(request, plot_id):
    plot = get_object_or_404(FarmerPlot, id=plot_id, farmer=request.user)


    if request.method == "POST":
        try:
            crop_name = request.POST.get("crop_name")
            planting_date = request.POST.get("planting_date")
            harvest_date = request.POST.get("harvest_date")
            number_of_plants = request.POST.get("number_of_plants")

            if not all([crop_name, planting_date, number_of_plants]):
                raise ValueError("All required fields must be filled")

            Crop.objects.create(
                plot=plot,
                crop_name=crop_name,
                planting_date=planting_date,
                harvest_date=harvest_date or None,
                number_of_plants=number_of_plants,
            )

            # ✅ HTMX success → redirect
            if request.headers.get("HX-Request"):
                response = HttpResponse()
                response["HX-Redirect"] = f"/my-crops"
                return response

            messages.success(request, "Crop added successfully")
            return redirect("plot-crops", plot_id=plot.id)

        except Exception as e:
            if request.headers.get("HX-Request"):
                return render(
                    request,
                    "partials/crop_error.html",
                    {"error": str(e)}
                )
            messages.error(request, str(e))

    return render(
        request,
        "pages/add_crop.html",
        {
            "plot": plot
        }
    )
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib import messages

def add_plot(request):
    if request.method == "POST":
        try:
            ward = request.POST.get("ward")
            survey_block = request.POST.get("survey_block")
            survey_number = request.POST.get("survey_number")
            sub_survey_number = request.POST.get("sub_survey_number")
            land_type = request.POST.get("land_type")
            area = request.POST.get("area")

            if not all([
                ward,
                survey_block,
                survey_number,
                sub_survey_number,
                land_type,
                area,
            ]):
                raise ValueError("All fields are required")

            FarmerPlot.objects.create(
                farmer=request.user,
                ward_no=ward,
                survey_block=survey_block,
                survey_number=survey_number,
                sub_survey_block=sub_survey_number,
                type_of_land=land_type,
                area=area,
            )

            # ✅ HTMX redirect
            if request.headers.get("HX-Request"):
                response = HttpResponse()
                response["HX-Redirect"] = reverse("farmer:my-crops")
                return response

            messages.success(request, "Plot added successfully")
            return redirect("farmer:my-crops")

        except Exception as e:
            messages.error(request, str(e))

    return render(
        request,
        "pages/add_plot.html",
        {
            "wards": WARD_LIST,
            "land_types": LAND_TYPES,
        }
    )



# @require_http_methods(["POST", "DELETE"])
# def delete_plot(request, plot_id):
#     plot = get_object_or_404(FarmerPlot, id=plot_id)

#     # Optional: ownership check (HIGHLY recommended)
#     if plot.farmer != request.user:
#         return HttpResponse("Unauthorized", status=403)

#     plot.delete()

#     # HTMX request
#     if request.headers.get("HX-Request"):
#         return HttpResponse(status=204)  # HTMX removes target

#     # Normal request
#     return redirect("farmer:my-crops")
@require_http_methods(["POST"])
def delete_plot(request, plot_id):
    plot = get_object_or_404(FarmerPlot, id=plot_id)

    if plot.farmer != request.user:
        return HttpResponse("Unauthorized", status=403)

    plot.delete()
    return redirect("farmer:my-crops")


@require_http_methods(["POST", "DELETE"])
def delete_crop(request, crop_id):
    crop = get_object_or_404(Crop, id=crop_id)

    # Optional: ownership check (HIGHLY recommended)
    if crop.plot.farmer != request.user:
        return HttpResponse("Unauthorized", status=403)

    crop.delete()

    # HTMX request
    if request.headers.get("HX-Request"):
        return HttpResponse(status=204)  # HTMX removes target

    # Normal request
    return redirect("farmer:my-crops")

@require_http_methods(["GET", "POST"])
def edit_crop(request, crop_id):
    crop = get_object_or_404(Crop, id=crop_id, plot__farmer=request.user)

    if request.method == "POST":
        try:
            crop.crop_name = request.POST.get("crop_name")
            crop.planting_date = request.POST.get("planting_date")
            crop.harvest_date = request.POST.get("harvest_date") or None
            crop.number_of_plants = request.POST.get("number_of_plants")

            if not crop.crop_name or not crop.planting_date or not crop.number_of_plants:
                raise ValueError("All required fields must be filled")

            crop.save()

            response = HttpResponse()
            response["HX-Redirect"] = "/my-crops"
            return response

        except Exception as e:
            return render(
                request,
                "partials/crop_error.html",
                {"error": str(e)}
            )

    # GET → return PARTIAL ONLY
    return render(
        request,
        "partials/edit_crop_form.html",
        {"crop": crop}
    )

@require_http_methods(["GET", "POST"])
def edit_plot(request, plot_id):
    plot = get_object_or_404(FarmerPlot, id=plot_id, farmer=request.user)

    if request.method == "POST":
        try:
            plot.ward_no = request.POST.get("ward")
            plot.survey_block = request.POST.get("survey_block")
            plot.survey_number = request.POST.get("survey_number")
            plot.sub_survey_block = request.POST.get("sub_survey_number")
            plot.type_of_land = request.POST.get("land_type")
            plot.area = request.POST.get("total_extent")

            if not all([
                plot.ward_no,
                plot.survey_block,
                plot.survey_number,
                plot.sub_survey_block,
                plot.type_of_land,
                plot.area,
            ]):
                raise ValueError("All fields are required")

            plot.save()

            response = HttpResponse()
            response["HX-Redirect"] = "/my-crops"
            return response

        except Exception as e:
            return render(
                request,
                "partials/plot_error.html",
                {"error": str(e)}
            )

    # GET → return PARTIAL ONLY
    return render(
        request,
        "partials/edit_plot_form.html",
        {
            "plot": plot,
            "wards": WARD_LIST,
            "land_types": LAND_TYPES,
        }
    )
    

def schemes(request):
    farmer_caste = request.user.farmerprofile.caste

    schemes = Scheme.objects.filter(
        Q(castes__icontains="all") |
        Q(castes__icontains=farmer_caste)
    )

    return render(request, "pages/schemes.html", {"schemes": schemes})




def gallery(request):
    items = GalleryItem.objects.all().order_by("-uploaded_at")
    
    return render(
        request,
        "pages/gallery_view_page.html",
        {
            "images": items
        }
    )