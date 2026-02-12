from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from allauth.mfa.utils import is_mfa_enabled
from .models import Scheme,Notification,CashMemo
from apps.accounts.models import FarmerProfile
from django.utils import timezone
from datetime import timedelta
from apps.farmer.models import Crop

from django.shortcuts import render, redirect, get_object_or_404
from .forms import SchemeForm,NotificationForm
@login_required
def officer_home(request):
    if request.user.role not in ["officer", "sub_officer"]:
        return HttpResponseForbidden("Access denied")

    mfa_status = is_mfa_enabled(request.user)

    if not mfa_status:
        return redirect("mfa_activate_totp")

    # --- AUTO-DELETE LOGIC ---
    # 1. Define the limit (e.g., 30 days)
    cutoff_date = timezone.now() - timedelta(days=30)
    
    # 2. Silently delete old notifications
    # .delete() on a queryset is very fast and efficient
    Notification.objects.filter(created_at__lt=cutoff_date).delete()
    # -------------------------
    return render(
        request,
        "officer/officer_home.html",
        {
            "mfa_enabled": mfa_status,
            'pending_approvals': 12,
        'active_farmers': 148,
        'scheduled_visits': 4,
        }
    )

import openpyxl
from django.db.models import Q
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import render

# def farmer_list(request):
#     if request.user.role not in ["officer", "subofficer"]:
#         return HttpResponseForbidden("Access denied")

#     # 1. Get initial QuerySet
#     farmers = FarmerProfile.objects.select_related("user").filter(user__role="farmer")

#     # 2. Apply Filters (Search, Age, Caste)
#     query = request.GET.get('search', '')
#     age_filter = request.GET.get('age', '')
#     caste_filter = request.GET.get('caste', '')

#     if query:
#         farmers = farmers.filter(
#             Q(user__username__icontains=query) |
#             Q(user__first_name__icontains=query) |
#             Q(phone__icontains=query) |
#             Q(address__icontains=query)
#         )
    
#     if age_filter:
#         farmers = farmers.filter(age=age_filter)
    
#     if caste_filter:
#         farmers = farmers.filter(caste__iexact=caste_filter)

#     # 3. Handle HTMX (Return only the card grid)
#     if request.headers.get('HX-Request'):
#         return render(request, "officer/partials/farmer_cards.html", {"farmers": farmers})

#     # 4. Normal Page Load
#     return render(request, "officer/farmers.html", {
#         "farmers": farmers,
#         "query": query,
#         "caste_list": FarmerProfile.objects.values_list('caste', flat=True).distinct()
#     })
from django.core.paginator import Paginator

@login_required
def farmer_list(request):
    if request.user.role not in ["officer", "sub_officer"]:
        return HttpResponseForbidden("Access denied")

    farmers_list = FarmerProfile.objects.select_related("user").filter(user__role="farmer").order_by('user__username')

    # Filtering logic
    query = request.GET.get('search', '')
    age_filter = request.GET.get('age', '')
    caste_filter = request.GET.get('caste', '')

    if query:
        farmers_list = farmers_list.filter(
            Q(user__username__icontains=query) |
            Q(phone__icontains=query)
        )
    if age_filter:
        farmers_list = farmers_list.filter(age=age_filter)
    if caste_filter:
        farmers_list = farmers_list.filter(caste__iexact=caste_filter)

    # Pagination: 20 records per page
    paginator = Paginator(farmers_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        "farmers": page_obj,  # 'farmers' is now a Page object
        "caste_list": FarmerProfile.objects.values_list('caste', flat=True).distinct(),
    }

    if request.headers.get('HX-Request'):
        return render(request, "officer/partials/farmer_cards.html", context)

    return render(request, "officer/farmers.html", context)

def export_farmers_excel(request):
    # 1. Fetch the base queryset
    farmers = FarmerProfile.objects.select_related("user").filter(user__role="farmer")
    
    # 2. Re-apply the EXACT same filters as your list view
    query = request.GET.get('search', '')
    age_filter = request.GET.get('age', '')
    caste_filter = request.GET.get('caste', '')

    if query:
        farmers = farmers.filter(
            Q(user__username__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(phone__icontains=query)
        )
    
    if age_filter:
        farmers = farmers.filter(age=age_filter)
    
    if caste_filter:
        farmers = farmers.filter(caste__iexact=caste_filter)

    # 3. Create Excel
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Farmers"
    ws.append(['Name', 'Phone', 'Age', 'Caste', 'Address'])

    for f in farmers:
        name = f.user.get_full_name() or f.user.username
        ws.append([name, f.phone, f.age, f.caste, f.address])

    # 4. Return as File Download
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=farmers_report.xlsx'
    wb.save(response)
    return response

TEMP_DIARY = []

@login_required
def work_diary(request):
    if request.user.role not in ["officer", "sub_officer"]:
        return HttpResponseForbidden("Access denied")

    global TEMP_DIARY

    if request.method == "POST":
        description = request.POST.get("description")
        if description:
            TEMP_DIARY.insert(0, {
                "description": description,
                "created_at": "Just now"
            })

        return redirect("officer:work-diary")

    return render(request, "officer/work_diary.html", {
        "entries": TEMP_DIARY
    })
@login_required
def group_list(request):
    groups = FarmerProfile.objects.select_related("user").filter(
        user__role="group"
    )

    return render(request, "officer/groups.html", {
        "groups": groups
    })


@login_required
def manage_scheme(request, pk=None):
    # If pk is provided, we are EDITING. Otherwise, we are ADDING.
    scheme = get_object_or_404(Scheme, pk=pk) if pk else None
    
    if request.method == "POST":
        form = SchemeForm(request.POST, request.FILES, instance=scheme)
        if form.is_valid():
            form.save()
            return redirect('officer:scheme-list')
    else:
        form = SchemeForm(instance=scheme)
    
    return render(request, "officer/scheme_form.html", {
        "form": form,
        "is_edit": pk is not None
    })

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages

@login_required
def delete_scheme(request, pk):
    scheme = get_object_or_404(Scheme, pk=pk)
    if request.method == "POST":
        scheme.delete()
        messages.success(request, "Scheme deleted successfully.")
        return redirect('officer:scheme-list')
    
    # If accessed via GET, we can redirect to the edit page or show a confirmation
    return redirect('officer:scheme-edit', pk=pk)


from django.core.paginator import Paginator
from django.db.models import Q

@login_required
def scheme_list(request):
    # Order by '-created_at' for latest first
    scheme_list = Scheme.objects.all().order_by('-created_at')

    # Optional: Search filtering (if you kept the search bar in schemes.html)
    query = request.GET.get('search', '')
    if query:
        scheme_list = scheme_list.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query)
        )

    # Pagination: 20 records per page
    paginator = Paginator(scheme_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        "schemes": page_obj,  # 'schemes' is now a Page object
    }

    if request.headers.get('HX-Request'):
        return render(request, "officer/partials/scheme_table.html", context)

    return render(request, "officer/schemes.html", context)

from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from .models import Notification

@login_required
def notification_list(request):
    # Get latest first
    notif_list = Notification.objects.all().order_by('-created_at')
    
    # Pagination: 20 per page
    paginator = Paginator(notif_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    if request.headers.get('HX-Request'):
        return render(request, "officer/partials/notification_table.html", {"notifications": page_obj})

    return render(request, "officer/notifications.html", {"notifications": page_obj})

@login_required
def delete_notification(request, pk):
    notif = get_object_or_404(Notification, pk=pk)
    if request.method == "POST":
        notif.delete()
    return redirect('officer:notification-list')

@login_required
def create_notification(request):

    if request.method == "POST":
        form = NotificationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('officer:notification-list')
    else:
        form = NotificationForm()

    return render(request, "officer/notification_form.html", {"form": form})

@login_required
def crop_list(request):
    crops = Crop.objects.all()

    return render(request, "officer/crops.html", {
        "crops": crops
    })

@login_required
def cash_memo(request):
    memos = Application.objects.filter(
        approved=True
    ).select_related("farmer")

    return render(request, "officer/cash_memo.html", {
        "memos": memos
    })
