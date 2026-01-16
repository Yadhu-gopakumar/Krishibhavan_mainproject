from django.shortcuts import render,redirect
import time
from .models import FarmerPlot
from django.contrib import messages


WARD_LIST = [
    (1, "Manthuruthy"),
    (2, "Parackal"),
    (3, "Vallimala"),
    (4, "Kavunnada"),
    (5, "Myladi"),
    (6, "Nilampdinga"),
    (7, "Devagiri"),
    (8, "Nedumanni"),
    (9, "Mulayamvely"),
    (10, "Aranappara"),
    (11, "Kumbikkapuzha"),
    (12, "Chathanpara"),
    (13, "Chelacombu"),
    (14, "Muthiramala"),
    (15, "Nethalloor"),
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
    time.sleep(1.5)  # ⏳ delay in seconds
    return render(request, "pages/my_crops.html")

def add_crop(request):
    time.sleep(1.5)  # ⏳ delay in seconds
    return render(request, "pages/add_crop.html")




from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import HttpResponse
from .models import FarmerPlot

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

            # ✅ SUCCESS
            if request.headers.get("HX-Request"):
                response = HttpResponse()
                response["HX-Redirect"] = "/farmer/my-crops/"
                return redirect("my-crops")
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
