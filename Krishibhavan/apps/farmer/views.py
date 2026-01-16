from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from .models import FarmerPlot, Crop
import datetime
import time



WARD_LIST = [
    (1, "Manthuruthy(1)"),
    (2, "Parackal(2)"),
    (3, "Vallimala(3)"),
    (4, "Kavunnada(4)"),
    (5, "Myladi(5)"),
    (6, "Nilampdinga(6)"),
    (7, "Devagiri(7)"),
    (8, "Nedumanni(8)"),
    (9, "Mulayamvely(9)"),
    (10, "Aranappara(10)"),
    (11, "Kumbikkapuzha(11)"),
    (12, "Chathanpara(12)"),
    (13, "Chelacombu(13)"),
    (14, "Muthiramala(14)"),
    (15, "Nethalloor(15)"),
]
LAND_TYPES = [
    ("garden", "Garden Land"),
    ("wet", "Wet Land"),
    ("dry", "Dry Land"),
]

# Create your views here.
def farmer_home(request):


    return render(request,"pages/homepage.html")

def market_rates(request):
    time.sleep(1.5)  # ⏳ delay in seconds
    return render(request, "pages/market_rates.html")

def notifications(request):
    time.sleep(1.5)  # ⏳ delay in seconds
    return render(request, "pages/notifications.html")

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

def add_plot(request):

    if request.method == "POST":
        try:
            # Basic validation
            ward = request.POST.get("ward")
            survey_block = request.POST.get("survey_block")
            survey_number = request.POST.get("survey_number")
            sub_survey_number = request.POST.get("sub_survey_number")
            land_type = request.POST.get("land_type")
            total_extent = request.POST.get("total_extent")

            if not all([
                ward,
                survey_block,
                survey_number,
                sub_survey_number,
                land_type,
                total_extent,
            ]):
                raise ValueError("All fields are required")

            plot = FarmerPlot.objects.create(
                farmer=request.user,
                ward_no=ward,
                survey_block=survey_block,
                survey_number=survey_number,
                sub_survey_block=sub_survey_number,
                type_of_land=land_type,
                area=total_extent,
            )

            if request.headers.get("HX-Request"):
                response = HttpResponse()
                response["HX-Redirect"] = "/my-crops"
                return response

            messages.success(request, "Plot added successfully")
            return redirect("my-crops")

        except Exception as e:
            # ❌ ERROR HANDLING
            error_message = str(e) or "Failed to add plot"

            if request.headers.get("HX-Request"):
                return render(
                    request,
                    "partials/plot_error.html",
                    {"error": error_message}
                )

            messages.error(request, error_message)

    return render(
        request,
        "pages/add_plot.html",
        {
            "wards": WARD_LIST,
            "land_types": LAND_TYPES,
        }
    )


def edit_plot(request, plot_id):
    pass

def delete_plot(request, plot_id):
    pass


def edit_crop(request, plot_id):
    pass