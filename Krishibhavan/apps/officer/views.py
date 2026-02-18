from django.contrib.auth.decorators import login_required
from allauth.mfa.utils import is_mfa_enabled
from .models import Scheme,Notification,CashMemo,FieldVisit
from apps.accounts.models import FarmerProfile
from django.utils import timezone
from apps.farmer.models import Crop
import openpyxl
from django.db.models import Q
from django.http import HttpResponse, HttpResponseForbidden
from django.core.paginator import Paginator
from .forms import SchemeForm,NotificationForm
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from datetime import datetime, timedelta
from decimal import Decimal
from django.contrib.auth import get_user_model
from datetime import date
from apps.accounts.models import FarmerProfile
from django.views.decorators.http import require_POST

User=get_user_model()

from django.db.models import Q

@login_required
def officer_home(request):
    if request.user.role not in ["officer", "sub_officer"]:
        return HttpResponseForbidden("Access denied")

    # MFA Check
    mfa_status = is_mfa_enabled(request.user)
    if not mfa_status:
        return redirect("mfa_activate_totp")

    # --- HOUSEKEEPING ---
    cutoff_date = timezone.now() - timedelta(days=30)
    Notification.objects.filter(created_at__lt=cutoff_date).delete()

    # --- DATA FETCHING ---
    # 1. Recent Users for the sidebar/list
    recent_users = User.objects.filter(
        role="farmer",
        date_joined__gte=timezone.now() - timedelta(days=7)
    ).order_by("-date_joined")[:5]

    # 2. Total Registered Farmers
    total_farmers = FarmerProfile.objects.filter(user__role='farmer').count()

    # 3. Today's Field Visits (Farmers registered today needing verification)
    # Alternatively: Farmers with land_area as 0 or null
    today_visits = FarmerProfile.objects.filter(
        Q(land_area__isnull=True) | Q(land_area=0)
    ).count()

    # 4. Cash Memo Status
    today_memo = CashMemo.objects.filter(date=timezone.now().date()).first()

    return render(
        request,
        "officer/officer_home.html",
        {
            "mfa_enabled": mfa_status,
            "total_farmers": total_farmers,
            "pending_visits": today_visits,  # Pass this to the HTML
            "today_memo": today_memo,
            "recent_users": recent_users,
        }
    )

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
def manage_group(request):
    if request.method == "POST":
        group_id = request.POST.get('group_id')
        group_name = request.POST.get('group_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        if group_id:
            # --- EDIT MODE ---
            profile = get_object_or_404(FarmerProfile, id=group_id)
            user = profile.user
            user.first_name = group_name  # Using first_name to store Group Name
            user.username = phone         # Sync username with phone
            user.save()

            profile.phone = phone
            profile.address = address
            profile.save()
            messages.success(request, f"Group '{group_name}' updated.")
        else:
            # --- ADD MODE ---
            if User.objects.filter(username=phone).exists():
                messages.error(request, "This phone number is already registered.")
            else:
                user = User.objects.create_user(
                    username=phone,
                    password=phone,
                    first_name=group_name,
                    role="group"
                )
                FarmerProfile.objects.create(user=user, phone=phone, address=address)
                messages.success(request, f"New group '{group_name}' registered.")

        return redirect('officer:group-list')

@require_POST
@login_required
def delete_group(request, group_id):
    profile = get_object_or_404(FarmerProfile, id=group_id)
    profile.user.delete() # CASCADE deletes the profile
    
    # Fetch updated list for HTMX swap
    groups = FarmerProfile.objects.select_related("user").filter(user__role="group")
    return render(request, "officer/partials/group_table.html", {"groups": groups})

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

@login_required
def delete_scheme(request, pk):
    scheme = get_object_or_404(Scheme, pk=pk)
    if request.method == "POST":
        scheme.delete()
        messages.success(request, "Scheme deleted successfully.")
        return redirect('officer:scheme-list')
    
    # If accessed via GET, we can redirect to the edit page or show a confirmation
    return redirect('officer:scheme-edit', pk=pk)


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
    # 1. Overall Totals
    total_crops = Crop.objects.count()
    total_plants = Crop.objects.aggregate(total=Sum('number_of_plants'))['total'] or 0
    unique_crops = Crop.objects.values('crop_name').distinct().count()

    # 2. Ward-wise Statistics (Fixed: changed 'plot__ward' to 'plot__ward_no')
    ward_stats = Crop.objects.values('plot__ward_no').annotate(
        count=Count('id')
    ).order_by('plot__ward_no')

    # 3. Detailed List
    crops = Crop.objects.select_related('plot').all().order_by('-planting_date')

    return render(request, "officer/crops.html", {
        "crops": crops,
        "total_crops": total_crops,
        "total_plants": total_plants,
        "unique_crops": unique_crops,
        "ward_stats": ward_stats,
    })

@login_required
def cash_memo(request):
    today = timezone.now().date()
    # Fetch today's record for this officer
    today_memo = CashMemo.objects.filter(officer=request.user, date=today).first()

    if request.method == "POST":
        
        amount = Decimal(request.POST.get("amount"))
        action = request.POST.get('action')

        if action == "open_day" and not today_memo:
            CashMemo.objects.create(
                officer=request.user,
                opening_cash=amount,
                date=today
            )
            messages.success(request, "Opening balance recorded.")

        elif action == "fix_opening" and today_memo and not today_memo.is_closed:
            today_memo.opening_cash = amount
            today_memo.save()
            messages.success(request, "Opening balance corrected.")
        
        elif action == "close_day" and today_memo and not today_memo.is_closed:
            today_memo.closing_cash = Decimal(amount)
            today_memo.is_closed = True
            today_memo.save()
            messages.success(request, "Day closed and record locked.")


        else:
            messages.error(request, "Invalid operation.")

        return redirect(request.path)

    # Only show data belonging to the logged-in officer
    memos_list = CashMemo.objects.filter(officer=request.user)

    # --- 1. SEARCH & FILTERING ---
    q = request.GET.get('q')
    if q:
        memos_list = memos_list.filter(Q(date__icontains=q))

    # Range filtering (3 months, 6 months)
    date_range = request.GET.get('range')
    today = datetime.now().date()
    if date_range == '3m':
        memos_list = memos_list.filter(date__gte=today - timedelta(days=90))
    elif date_range == '6m':
        memos_list = memos_list.filter(date__gte=today - timedelta(days=180))

    # --- 2. EXCEL EXPORT ---
    if 'export' in request.GET:
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename=CashMemo_{today}.xlsx'
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Cash Memos"
        ws.append(['Date', 'Opening Cash', 'Closing Cash', 'Difference', 'Status'])
        
        for memo in memos_list:
            ws.append([
                memo.date.strftime("%Y-%m-%d"), 
                memo.opening_cash, 
                memo.closing_cash or 0, 
                memo.balance_difference() or 0,
                "Closed" if memo.is_closed else "Open"
            ])
        wb.save(response)
        return response

    # --- 3. PAGINATION ---
    paginator = Paginator(memos_list, 10) # 10 records per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj, # from your pagination logic
        "today_memo": today_memo,
    }
    return render(request, "officer/cash_memo.html", context)

@login_required
def schedule_visit_view(request):
    # Handle the creation of a new visit
    if request.method == "POST":
        visit_date = request.POST.get('visit_date')
        visit_time = request.POST.get('visit_time')
        purpose = request.POST.get('purpose')
        
        FieldVisit.objects.create(
            officer=request.user,
            visit_date=visit_date,
            visit_time=visit_time,
            purpose=purpose,
            status='scheduled'
        )
        return redirect(request.path)
    
    today = timezone.now().date()
    current_month = today.month
    current_year = today.year

    # 1. Fetch Today's Visits
    todays_visits = FieldVisit.objects.filter(
        officer=request.user, 
        visit_date=today
    ).exclude(status='cancelled')

    # 2. Fetch This Month's Visits
    monthly_visits = FieldVisit.objects.filter(
        officer=request.user,
        visit_date__month=current_month,
        visit_date__year=current_year
    ).order_by('-visit_date')

    return render(request, "officer/schedule_visit.html", {
        "todays_visits": todays_visits,
        "monthly_visits": monthly_visits,
    })

@login_required
def add_farmer(request):
    if request.method == "POST":
        farmer_id = request.POST.get('farmer_id')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone = request.POST.get('phone') # This will be our username

        if farmer_id:
            # --- EDIT MODE ---
            farmer = FarmerProfile.objects.get(id=farmer_id)
            user = farmer.user
            user.first_name = first_name
            user.last_name = last_name
            # If phone changes, update username too
            user.username = phone 
            user.save()

            farmer.phone = phone
            farmer.age = request.POST.get('age')
            farmer.caste = request.POST.get('caste')
            farmer.address = request.POST.get('address')
            farmer.save()
            messages.success(request, "Farmer updated successfully.")
        
        else:
            # --- ADD MODE ---
            # Check if a user with this phone already exists to avoid errors
            if User.objects.filter(username=phone).exists():
                messages.error(request, "A farmer with this phone number is already registered.")
                return redirect('officer:farmer-list')

            user = User.objects.create_user(
                username=phone,
                password=phone, 
                first_name=first_name,
                last_name=last_name,
                role='farmer'
            )
            FarmerProfile.objects.create(
                user=user, 
                phone=phone, 
                age=request.POST.get('age'), 
                caste=request.POST.get('caste'), 
                address=request.POST.get('address')
            )

        return redirect('officer:farmer-list')

from django.views.decorators.http import require_POST

@require_POST
@login_required
def delete_farmer(request, farmer_id):
    try:
        farmer = FarmerProfile.objects.get(id=farmer_id)
        farmer.user.delete()
        messages.success(request, "Farmer record deleted successfully.")
    except FarmerProfile.DoesNotExist:
        messages.error(request, "Farmer not found.")
    return redirect('officer:farmer-list')

from django.shortcuts import render
from django.db.models import Sum, Count, F, DecimalField
from django.contrib.auth.decorators import login_required
from apps.ekart.models import EkartItem

@login_required
def emarket_view(request):
    total_listings = EkartItem.objects.count()

    total_quantity = (
        EkartItem.objects.aggregate(Sum('quantity'))['quantity__sum'] or 0
    )

    total_market_value = (
        EkartItem.objects.aggregate(
            total=Sum(F('price') * F('quantity'), output_field=DecimalField())
        )['total'] or 0
    )

    items = EkartItem.objects.select_related('user').order_by('-created_at')

    return render(
        request,
        "officer/emarket_dashboard.html",
        {
            "items": items,
            "total_listings": total_listings,
            "total_quantity": total_quantity,
            "total_market_value": total_market_value,
        }
    )
