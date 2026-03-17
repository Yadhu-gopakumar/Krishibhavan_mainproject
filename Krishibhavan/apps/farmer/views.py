from datetime import date
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from .models import FarmerPlot, Crop
from django.urls import reverse
from django.views.decorators.http import require_http_methods
import datetime
import time
from weasyprint import HTML
from django.contrib.auth.decorators import login_required
from apps.accounts.models import FarmerProfile
from django.template.loader import render_to_string
from django.db.models import Q
from apps.officer.models import GalleryItem,Notification,Scheme
from apps.accounts.utils import decrypt_data
import os
from django.conf import settings
from django.templatetags.static import static
from pathlib import Path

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
def application_form_check(request):
    plots = FarmerPlot.objects.filter(farmer=request.user)
    count = plots.count()

    if count == 0:
        # Optional: Trigger a simple JS alert if no plots exist
        return HttpResponse('<script>alert("Please add a plot first!");</script>')

    if count == 1:
        # Only one plot? Tell HTMX to redirect the whole page
        response = HttpResponse()
        response['HX-Redirect'] = f"{reverse('farmer:application_form')}?plot_id={plots.first().id}"
        return response

    # Multiple plots? Return the Modal HTML
    return render(request, "partials/plot_selection_modal.html", {"plots": plots})

# @login_required
# def application_form(request):
#     profile = get_object_or_404(FarmerProfile, user=request.user)

#     # Decrypt values
#     raw_account = decrypt_data(profile.account_no)
#     decrypted_ifsc = decrypt_data(profile.ifsc_code) or ""
#     all_plots = FarmerPlot.objects.filter(farmer=request.user)

#     # Get the specific plot selected via GET parameter
#     selected_plot_id = request.GET.get('plot_id')
#     selected_plot = None
#     if selected_plot_id:
#         selected_plot = all_plots.filter(id=selected_plot_id).first()

#     # Mask account number
#     if raw_account and len(raw_account) > 4:
#         masked_account = "*" * (len(raw_account) - 4) + raw_account[-4:]
#     else:
#         masked_account = raw_account or ""

#     return render(
#         request,
#         "pages/application_form.html",
#         {
#             "profile": profile,
#             "today": date.today(),
#             "all_plots": all_plots,
#             "selected_plot": selected_plot,
#             "masked_account": masked_account,
#             "decrypted_ifsc": decrypted_ifsc,
#         }
#     )

@login_required
def application_form(request):
    profile = get_object_or_404(FarmerProfile, user=request.user)
    all_plots = FarmerPlot.objects.filter(farmer=request.user)

    selected_plot_id = request.GET.get("plot_id")

    if not selected_plot_id:
        if all_plots.count() == 1:
            return redirect(f"{reverse('farmer:application_form')}?plot_id={all_plots.first().id}")
        elif all_plots.count() > 1:
            return render(request, "partials/plot_selection_modal.html", {"plots": all_plots})
        else:
            return HttpResponse("Please add a plot first.")

    selected_plot = get_object_or_404(all_plots, id=selected_plot_id)

    raw_account = decrypt_data(profile.account_no)
    decrypted_ifsc = decrypt_data(profile.ifsc_code) or ""

    masked_account = "*" * (len(raw_account) - 4) + raw_account[-4:] if raw_account and len(raw_account) > 4 else raw_account or ""

    return render(
        request,
        "pages/application_form.html",
        {
            "profile": profile,
            "today": date.today(),
            "all_plots": all_plots,
            "selected_plot": selected_plot,
            "masked_account": masked_account,
            "decrypted_ifsc": decrypted_ifsc,
        },
    )

# def application_form_pdf(request):
#     profile = get_object_or_404(FarmerProfile, user=request.user)

#     selected_plot_id = request.GET.get('plot_id')
#     if not selected_plot_id:
#         return HttpResponse("Plot not selected", status=400)

#     # selected_plot = get_object_or_404(FarmerPlot, id=selected_plot_id, farmer=request.user)

#     if farmer_id:
#         profile = get_object_or_404(FarmerProfile, user_id=farmer_id)
#         selected_plot = get_object_or_404(
#             FarmerPlot,
#             id=selected_plot_id,
#             farmer_id=farmer_id
#         )
#     else:
#         profile = get_object_or_404(FarmerProfile, user=request.user)
#         selected_plot = get_object_or_404(
#             FarmerPlot,
#             id=selected_plot_id,
#             farmer=request.user
#         )
    
#     raw_account = decrypt_data(profile.account_no)
#     decrypted_ifsc = decrypt_data(profile.ifsc_code) or ""

#     if raw_account and len(raw_account) > 4:
#         masked_account = "*" * (len(raw_account) - 4) + raw_account[-4:]
#     else:
#         masked_account = raw_account or ""

#     html_string = render_to_string(
#         "pages/application_form.html",
#         {
#             "profile": profile,
#             "today": date.today(),
#             "selected_plot": selected_plot,
#             "masked_account": raw_account,
#             "decrypted_ifsc": decrypted_ifsc,
#             "request": request,
#         }
#     )

#     # Add base_url=request.build_absolute_uri('/')
#     # This converts /media/barcodes/... into http://127.0.0.1:8000/media/barcodes/...
#     pdf = HTML(string=html_string, base_url=request.build_absolute_uri('/')).write_pdf()

#     response = HttpResponse(pdf, content_type="application/pdf")
#     response["Content-Disposition"] = f"attachment; filename=application_form_{profile.user.username}.pdf"

#     return response

def application_form_pdf(request):
    # Fetch both parameters
    selected_plot_id = request.GET.get('plot_id')
    farmer_id = request.GET.get('farmer_id')

    if farmer_id:
        # Officer side logic
        profile = get_object_or_404(FarmerProfile, user_id=farmer_id)
        
        # If downloading directly from the list, grab their first plot
        if not selected_plot_id:
            selected_plot = FarmerPlot.objects.filter(farmer_id=farmer_id).first()
            if not selected_plot:
                return HttpResponse("This farmer has no plots added.", status=400)
        else:
            selected_plot = get_object_or_404(FarmerPlot, id=selected_plot_id, farmer_id=farmer_id)
            
    else:
        # Farmer side logic
        profile = get_object_or_404(FarmerProfile, user=request.user)
        if not selected_plot_id:
            return HttpResponse("Plot not selected", status=400)
        selected_plot = get_object_or_404(FarmerPlot, id=selected_plot_id, farmer=request.user)
    
    raw_account = decrypt_data(profile.account_no)
    decrypted_ifsc = decrypt_data(profile.ifsc_code) or ""

    barcode_path = ""
    if profile.barcode_image:
        barcode_path = 'file://' + profile.barcode_image.path

    if raw_account and len(raw_account) > 4:
        masked_account = "*" * (len(raw_account) - 4) + raw_account[-4:]
    else:
        masked_account = raw_account or ""

    html_string = render_to_string(
        "pages/application_form.html",
        {
            "profile": profile,
            "today": date.today(),
            "selected_plot": selected_plot,
            "masked_account": raw_account, # You might want to pass masked_account here if you want it masked in the PDF
            "decrypted_ifsc": decrypted_ifsc,
            "request": request,
            "barcode_path": barcode_path,
        }
    )

    pdf = HTML(string=html_string, base_url=request.build_absolute_uri('/')).write_pdf()

    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = f"attachment; filename=application_form_{profile.user.username}.pdf"

    return response


@login_required
def application_form_2(request):
    profile = get_object_or_404(FarmerProfile, user=request.user)
    all_plots = FarmerPlot.objects.filter(farmer=request.user)

    selected_plot_id = request.GET.get("plot_id")
    logo_path = static('images/MIDH LOGO.jpg')

    if not selected_plot_id:
        if all_plots.count() == 1:
            return redirect(f"{reverse('farmer:application_form_2')}?plot_id={all_plots.first().id}")
        elif all_plots.count() > 1:
            return render(request, "partials/plot_selection_modal.html", {"plots": all_plots})
        else:
            return HttpResponse("Please add a plot first.")

    selected_plot = get_object_or_404(all_plots, id=selected_plot_id)

    raw_account = decrypt_data(profile.account_no)
    decrypted_ifsc = decrypt_data(profile.ifsc_code) or ""

    masked_account = "*" * (len(raw_account) - 4) + raw_account[-4:] if raw_account and len(raw_account) > 4 else raw_account or ""

    return render(
        request,
        "pages/application_form_2.html",
        {
            "profile": profile,
            "today": date.today(),
            "all_plots": all_plots,
            "selected_plot": selected_plot,
            "masked_account": masked_account,
            "decrypted_ifsc": decrypted_ifsc,
            "logo_path": logo_path,
        },
    )

@login_required
def application_form_2_pdf(request):
    # Fetch both parameters
    selected_plot_id = request.GET.get('plot_id')
    farmer_id = request.GET.get('farmer_id')
    logo_path = Path(os.path.join(settings.BASE_DIR, 'static', 'images', 'MIDH LOGO.jpg')).as_uri()

    if farmer_id and request.user.role != "officer":
        return HttpResponseForbidden()

    if farmer_id:
        # Officer side logic
        profile = get_object_or_404(FarmerProfile, user_id=farmer_id)
        
        # If downloading directly from the list, grab their first plot
        if not selected_plot_id:
            selected_plot = FarmerPlot.objects.filter(farmer_id=farmer_id).first()
            if not selected_plot:
                return HttpResponse("This farmer has no plots added.", status=400)
        else:
            selected_plot = get_object_or_404(FarmerPlot, id=selected_plot_id, farmer_id=farmer_id)
            
    else:
        # Farmer side logic
        profile = get_object_or_404(FarmerProfile, user=request.user)
        if not selected_plot_id:
            return HttpResponse("Plot not selected", status=400)
        selected_plot = get_object_or_404(FarmerPlot, id=selected_plot_id, farmer=request.user)
    
    raw_account = decrypt_data(profile.account_no)
    decrypted_ifsc = decrypt_data(profile.ifsc_code) or ""

    barcode_path = Path(profile.barcode_image.path).as_uri() if profile.barcode_image else ""

    if raw_account and len(raw_account) > 4:
        masked_account = "*" * (len(raw_account) - 4) + raw_account[-4:]
    else:
        masked_account = raw_account or ""

    # Note: Renders application_form_2.html
    html_string = render_to_string(
        "pages/application_form_2.html",
        {
            "profile": profile,
            "today": date.today(),
            "selected_plot": selected_plot,
            "masked_account": raw_account, 
            "decrypted_ifsc": decrypted_ifsc,
            "request": request,
            "logo_path": logo_path,
            "barcode_path": barcode_path,
        }
    )

    pdf = HTML(string=html_string, base_url=request.build_absolute_uri('/')).write_pdf()

    response = HttpResponse(pdf, content_type="application/pdf")
    # Updated the filename to distinguish it from the first form
    response["Content-Disposition"] = f"attachment; filename=application_form_2_{profile.user.username}.pdf"

    return response

def my_crops(request):
    plots = FarmerPlot.objects.filter(farmer=request.user).prefetch_related("crops")

    return render(request, "pages/my_crops.html",{"plots":plots})
from django.urls import reverse # Import reverse

def add_crop(request, plot_id):
    plot = get_object_or_404(FarmerPlot, id=plot_id, farmer=request.user)

    if request.method == "POST":
        try:
            crop_name = request.POST.get("crop_name")
            planting_date = request.POST.get("planting_date")
            # If the JS logic sends an empty string, convert it to None
            harvest_date_raw = request.POST.get("harvest_date")
            harvest_date = harvest_date_raw if harvest_date_raw else None
            
            number_of_plants = request.POST.get("number_of_plants")

            if not all([crop_name, planting_date, number_of_plants]):
                raise ValueError("All required fields must be filled")

            Crop.objects.create(
                plot=plot,
                crop_name=crop_name,
                planting_date=planting_date,
                harvest_date=harvest_date,
                number_of_plants=number_of_plants,
            )

            # ✅ Use reverse to get the URL dynamically
            if request.headers.get("HX-Request"):
                response = HttpResponse()
                # 'farmer:my-crops' matches your app_name and path name
                response["HX-Redirect"] = reverse('farmer:my-crops')
                return response

            messages.success(request, "Crop added successfully")
            return redirect("farmer:my-crops") # Consistent redirect

        except Exception as e:
            if request.headers.get("HX-Request"):
                # Ensure this partial exists to show errors inside the form
                return render(request, "partials/crop_error.html", {"error": str(e)})
            messages.error(request, str(e))

    return render(request, "pages/add_crop.html", {"plot": plot})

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

    if crop.plot.farmer != request.user:
        return HttpResponse("Unauthorized", status=403)

    crop.delete()

    if request.headers.get("HX-Request"):
        # Returning an empty string with 200 OK 
        # triggers HTMX to replace the target (the row) with nothing.
        return HttpResponse("", status=200)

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
            response["HX-Redirect"] = reverse('farmer:my-crops')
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
    

# def schemes(request):
#     farmer_caste = request.user.farmerprofile.caste

#     schemes = Scheme.objects.filter(
#         Q(castes__icontains="all") |
#         Q(castes__icontains=farmer_caste)
#     )

#     return render(request, "pages/schemes.html", {"schemes": schemes})

def farmer_schemes_view(request):
    # Fetch schemes where the current logged-in user is enrolled
    applied_schemes = Scheme.objects.filter(enrolled_farmers=request.user)
    
    return render(request, 'pages/schemes.html', {
        'schemes': applied_schemes
    })



def gallery(request):
    items = GalleryItem.objects.all().order_by("-uploaded_at")
    
    return render(
        request,
        "pages/gallery_view_page.html",
        {
            "images": items
        }
    )