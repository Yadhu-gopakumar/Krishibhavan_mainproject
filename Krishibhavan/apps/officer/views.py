from django.contrib.auth.decorators import login_required
from allauth.mfa.utils import is_mfa_enabled
from .models import Scheme,Notification,CashMemo,FieldVisit,EnrollmentDetail
from apps.accounts.utils import decrypt_data
from apps.accounts.models import FarmerProfile
from django.utils import timezone
from apps.farmer.models import Crop, FarmerPlot
import openpyxl
from django.db.models import Q
from django.core.paginator import Paginator
from .forms import SchemeForm,NotificationForm
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from datetime import datetime, timedelta,date
from decimal import Decimal
from django.views.decorators.http import require_POST
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from django.http import JsonResponse
from django.contrib.auth import get_user_model
from .models import WorkDiaryEntry
from .forms import WorkDiaryForm
from django.http import HttpResponse, HttpResponseForbidden
from django.db.models import Sum, Count, F, DecimalField
from apps.ekart.models import EkartItem

# from farmer.models import FarmerPlot

User = get_user_model()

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


    # 2. Today's Field Visits (Farmers registered today needing verification)
    today_visits = FieldVisit.objects.filter(
        officer=request.user,
        visit_date=date.today()
    )

    # Calculate the COUNT for the stat card
    pending_visits_count = today_visits.count()
    # 3. Cash Memo Status
    today_memo = CashMemo.objects.filter(date=timezone.now().date()).first()

    return render(
        request,
        "officer/officer_home.html",
        {
            "mfa_enabled": mfa_status,
            "pending_visits": today_visits, 
            "today_memo": today_memo,
            "recent_users": recent_users,
        }
    )

@login_required
def delete_field_visit(request, pk):
    # Ensure it's a POST request for security
    if request.method == "POST":
        # Only allow the officer who owns the record to delete it
        visit = get_object_or_404(FieldVisit, pk=pk, officer=request.user)
        
        visit.delete()        
    return redirect('officer:schedule-visit') # Adjust this to your list view

@login_required
def farmer_list(request):
    # 1. THE TRAFFIC COP: Immediate redirect if the user isn't an officer
    # This prevents session-mismatch "ghost" refreshes in production.
    role = getattr(request.user, 'role', None)
    if role not in ["officer", "sub_officer"]:
        # If they are a farmer, send them home; otherwise, deny access.
        if role == "farmer":
            return redirect('farmer:home')
        return HttpResponseForbidden("Access denied")

    # 2. BASE QUERYSET
    # Optimized with select_related to reduce database hits for user names.
    farmers_list = FarmerProfile.objects.select_related("user").filter(
        user__role="farmer"
    ).order_by('user__username')

    # 3. FILTERING LOGIC
    query = request.GET.get('search', '').strip()
    age_filter = request.GET.get('age', '')
    caste_filter = request.GET.get('caste', '')

    if query:
        farmers_list = farmers_list.filter(
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(phone__icontains=query)
        )
    if age_filter:
        farmers_list = farmers_list.filter(age=age_filter)
    if caste_filter:
        farmers_list = farmers_list.filter(caste__iexact=caste_filter)

    # 4. PAGINATION (Standard 20 per page)
    paginator = Paginator(farmers_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        "farmers": page_obj,
        "caste_list": FarmerProfile.objects.values_list('caste', flat=True).distinct(),
        "query": query, # Pass back to keep search input persistent
    }

    # 5. HTMX PARTIAL SWAP
    # Only returns the cards to prevent the "double-header" refresh bug.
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

from django.core.paginator import Paginator
@login_required
def work_diary(request):
    if request.user.role not in ["officer", "sub_officer"]:
        return HttpResponseForbidden("Access denied")

    today = datetime.today()
    selected_month = int(request.GET.get('month', today.month))
    selected_year = int(request.GET.get('year', today.year))

    # --- FIX START: Define the form ---
    if request.method == "POST":
        form = WorkDiaryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.user = request.user
            entry.save()
            return redirect(f"{request.path}?month={selected_month}&year={selected_year}")
    else:
        # Pre-set the date for the user's convenience based on selected month/year
        try:
            initial_date = datetime(selected_year, selected_month, 1).date()
        except ValueError:
            initial_date = today.date()
        form = WorkDiaryForm(initial={'date': initial_date})
    # --- FIX END ---

    # 1. Get the full queryset for this month
    all_entries = WorkDiaryEntry.objects.filter(
        user=request.user,
        date__month=selected_month,
        date__year=selected_year
    ).order_by("date", "time_from")

    # 2. Setup Paginator
    paginator = Paginator(all_entries, 7) 
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # 3. Abstract Calculations
    total_days = all_entries.values("date").distinct().count()
    holidays = all_entries.filter(day_type="HOLIDAY").values("date").distinct().count()
    casual_leave = all_entries.filter(day_type="CASUAL_LEAVE").values("date").distinct().count()
    tour_days = all_entries.exclude(place_to__isnull=True).exclude(place_to="").values("date").distinct().count()
    office_days = total_days - holidays - casual_leave

    context = {
        "form": form, # Now 'form' is guaranteed to exist!
        "page_obj": page_obj, 
        "selected_month": selected_month, 
        "selected_year": selected_year,
        "months_list": [(i, datetime(2000, i, 1).strftime('%B')) for i in range(1, 13)],
        "years_list": range(today.year - 5, today.year + 2),
        "total_days": total_days, 
        "holidays": holidays,
        "tour_days": tour_days, 
        "office_days": office_days, 
        "casual_leave": casual_leave,
    }
    return render(request, "officer/work_diary.html", context)

@login_required
def export_work_diary(request):
    month = int(request.GET.get('month', datetime.today().month))
    year = int(request.GET.get('year', datetime.today().year))
    
    entries = WorkDiaryEntry.objects.filter(
        user=request.user, date__month=month, date__year=year
    ).order_by("date", "time_from")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Work Diary"

    # Styles
    thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), 
                         top=Side(style='thin'), bottom=Side(style='thin'))
    center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
    bold_font = Font(bold=True)

    # Column Widths
    widths = [15, 12, 12, 20, 25, 12, 18, 45]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w

    # Header
    ws.merge_cells('A1:H1')
    ws.row_dimensions[1].height = 30
    title_date = datetime(year, month, 1)
    ws['A1'] = f"Work diary of {request.user.get_full_name() or request.user.username} for {title_date.strftime('%B %Y').upper()}"
    ws['A1'].font = Font(bold=True, size=14)
    ws['A1'].alignment = center_align

    # Table Headers
    headers = [("Date", "A2:A3"), ("Time of visit", "B2:C2"), ("Place of visit", "D2:E2"),
               ("Distance (km)", "F2:F3"), ("Mode of conveyance", "G2:G3"), ("Work done", "H2:H3")]
    for text, cell_range in headers:
        ws.merge_cells(cell_range)
        cell = ws[cell_range.split(':')[0]]
        cell.value, cell.font, cell.alignment = text, bold_font, center_align
        for row in ws[cell_range]:
            for c in row: c.border = thin_border

    # Sub-headers
    for coord, text in {'B3':"From", 'C3':"To", 'D3':"From", 'E3':"To"}.items():
        ws[coord] = text
        ws[coord].font, ws[coord].alignment, ws[coord].border = bold_font, center_align, thin_border

    # Data Rows
    row_num = 4
    date_groups = {}
    for entry in entries:
        ws.row_dimensions[row_num].height = 25
        d_str = entry.date.strftime('%d/%m/%Y')
        date_groups.setdefault(d_str, []).append(row_num)

        # Base Date Cell (Always Centered)
        date_cell = ws.cell(row=row_num, column=1, value=d_str)
        date_cell.border = thin_border
        date_cell.alignment = center_align

        if entry.day_type in ['HOLIDAY', 'CASUAL_LEAVE']:
            # Merge and set Holiday/Leave status
            ws.merge_cells(start_row=row_num, start_column=2, end_row=row_num, end_column=8)
            status_cell = ws.cell(row=row_num, column=2, value=entry.get_day_type_display().upper())
            status_cell.alignment = center_align
            status_cell.font = bold_font
            
            for col in range(2, 9):
                ws.cell(row=row_num, column=col).border = thin_border
        else:
            t_f = entry.time_from.strftime('%I:%M %p') if entry.time_from else ""
            t_t = entry.time_to.strftime('%I:%M %p') if entry.time_to else ""
            data = [t_f, t_t, entry.place_from, entry.place_to, entry.distance_km, entry.mode_of_conveyance, entry.work_done]
            
            # Start loop from Column 2 (B) because Column 1 (A) is handled above
            for col_idx, val in enumerate(data, 2):
                c = ws.cell(row=row_num, column=col_idx, value=val)
                c.alignment, c.border = center_align, thin_border
        row_num += 1

    # Apply vertical Date merge for Working Days with multiple entries
    for d_str, rows in date_groups.items():
        if len(rows) > 1:
            ws.merge_cells(start_row=rows[0], start_column=1, end_row=rows[-1], end_column=1)

    # --- ABSTRACT CALCULATIONS ---
    total_days = entries.values("date").distinct().count()
    holidays = entries.filter(day_type="HOLIDAY").values("date").distinct().count()
    casual_leave = entries.filter(day_type="CASUAL_LEAVE").values("date").distinct().count()
    tour_days = entries.exclude(place_to__isnull=True).exclude(place_to="").values("date").distinct().count()
    office_days = total_days - holidays - casual_leave

    row_num += 2 # Add space
    
    # Abstract Table Title
    ws.cell(row=row_num, column=1, value="MONTHLY ABSTRACT").font = bold_font
    row_num += 1

    abstract_data = [
        ("Total Days", total_days),
        ("No. of Holidays", holidays),
        ("No. of Days on Tour", tour_days),
        ("No. of Office Days", office_days),
        ("No. of Casual Leaves", casual_leave)
    ]

    for label, value in abstract_data:
        ws.cell(row=row_num, column=1, value=label).border = thin_border
        val_cell = ws.cell(row=row_num, column=2, value=value)
        val_cell.border = thin_border
        val_cell.alignment = center_align
        row_num += 1

    # Certification Text
    row_num += 2
    ws.merge_cells(start_row=row_num, start_column=1, end_row=row_num, end_column=8)
    cert_cell = ws.cell(row=row_num, column=1, value="Certified that I have verified and approved the work diary of Agricultural Assistants.")
    cert_cell.font = Font(italic=True)
    
    row_num += 1
    ws.cell(row=row_num, column=1, value="Submitted for approval.").font = Font(italic=True)

    # Response
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=Work_Diary_{title_date.strftime("%b_%Y")}.xlsx'
    wb.save(response)
    return response

@login_required
def delete_work_diary_entry(request, entry_id):
    entry = get_object_or_404(WorkDiaryEntry, id=entry_id, user=request.user)
    
    # Capture the month/year before deleting to redirect back to the same view
    month = entry.date.month
    year = entry.date.year
    
    if request.method == "POST":
        entry.delete()
        
    return redirect(f"/officer/work-diary/?month={month}&year={year}")

from django.db.models import Q

# @login_required
# def group_list(request):
#     groups = FarmerProfile.objects.select_related("user").filter(user__role="group").order_by("-user__date_joined")
#     query = request.GET.get('search', '').strip()

#     if query:
#         groups = groups.filter(
#             Q(user__first_name__icontains=query) |
#             Q(phone__icontains=query) |
#             Q(address__icontains=query)
#         )

#     # CHECK FOR HTMX REQUEST
#     if request.headers.get('HX-Request'):
#         return render(request, "officer/partials/group_table.html", {"groups": groups})

#     return render(request, "officer/groups.html", {"groups": groups})

# @login_required
# def manage_group(request):
#     if request.method == "POST":
#         group_id = request.POST.get('group_id')
#         group_name = request.POST.get('group_name')
#         phone = request.POST.get('phone')
#         address = request.POST.get('address')

#         if group_id:
#             # --- EDIT MODE ---
#             profile = get_object_or_404(FarmerProfile, id=group_id)
#             user = profile.user
#             user.first_name = group_name  # Using first_name to store Group Name
#             user.username = phone         # Sync username with phone
#             user.save()

#             profile.phone = phone
#             profile.address = address
#             profile.save()
#         else:
#             # --- ADD MODE ---
#             if User.objects.filter(username=phone).exists():
#                 messages.error(request, "This phone number is already registered.")
#             else:
#                 user = User.objects.create_user(
#                     username=phone,
#                     password=phone,
#                     first_name=group_name,
#                     role="group"
#                 )
#                 FarmerProfile.objects.create(user=user, phone=phone, address=address)
#                 messages.success(request, f"New group '{group_name}' registered.")

#         return redirect('officer:group-list')

# @require_POST
# @login_required
# def delete_group(request, group_id):
#     profile = get_object_or_404(FarmerProfile, id=group_id)
#     profile.user.delete() # CASCADE deletes the profile
    
#     # Fetch updated list for HTMX swap
#     groups = FarmerProfile.objects.select_related("user").filter(user__role="group")
#     return render(request, "officer/partials/group_table.html", {"groups": groups})

import json
import re
from django.db import transaction
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.shortcuts import render, get_object_or_404
from apps.accounts.utils import encrypt_data

@login_required
def group_list(request):
    groups = FarmerProfile.objects.select_related("user").filter(user__role="group").order_by("-user__date_joined")
    query = request.GET.get('search', '').strip()

    if query:
        groups = groups.filter(
            Q(user__first_name__icontains=query) |
            Q(phone__icontains=query) |
            Q(address__icontains=query)
        )

    if request.headers.get('HX-Request'):
        return render(request, "officer/partials/group_table.html", {"groups": groups})

    return render(request, "officer/groups.html", {"groups": groups})

@login_required
def manage_group(request):
    if request.method == "POST":
        group_id = request.POST.get('group_id')
        group_name = request.POST.get('group_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        
        # Bank Details
        bank_name = request.POST.get('bank_name')
        branch = request.POST.get('branch')
        acc_no = request.POST.get('account_no')
        ifsc = request.POST.get('ifsc_code')

        # Basic Validation
        if not re.match(r"^[0-9]{10}$", phone):
            return htmx_message(request, "danger", "Enter a valid 10-digit phone number.")

        try:
            with transaction.atomic():
                if group_id:
                    # --- EDIT MODE ---
                    profile = get_object_or_404(FarmerProfile, id=group_id)
                    user = profile.user
                    user.first_name = group_name
                    user.username = phone
                    user.save()

                    profile.phone = phone
                    profile.address = address
                    profile.bank_name = bank_name
                    profile.branch = branch
                    # Only re-encrypt if the field is provided in the form
                    if acc_no: profile.account_no = encrypt_data(acc_no)
                    if ifsc: profile.ifsc_code = encrypt_data(ifsc.upper())
                    profile.save()
                    msg = f"Group '{group_name}' updated successfully."
                
                else:
                    # --- ADD MODE ---
                    if User.objects.filter(username=phone).exists():
                        return htmx_message(request, "danger", "This phone number is already registered.")

                    # Auto-PIN: First 4 digits of phone
                    pin = phone[:4]

                    user = User.objects.create_user(
                        username=phone,
                        password=pin,
                        first_name=group_name,
                        role="group"
                    )
                    
                    FarmerProfile.objects.create(
                        user=user,
                        phone=phone,
                        address=address,
                        bank_name=bank_name,
                        branch=branch,
                        account_no=encrypt_data(acc_no) if acc_no else None,
                        ifsc_code=encrypt_data(ifsc.upper()) if ifsc else None
                    )
                    msg = f"New group '{group_name}' registered. Login PIN: {pin}"

            # --- SUCCESS RESPONSE FOR HTMX ---
            groups = FarmerProfile.objects.select_related("user").filter(user__role="group").order_by("-user__date_joined")
            
            # Combine the updated table and the message partial
            html = render_to_string("officer/partials/group_table.html", {"groups": groups}, request=request)
            msg_html = render_to_string("officer/partials/messages.html", {
                "message_type": "success", 
                "message_text": msg
            }, request=request)
            
            return HttpResponse(html + msg_html)

        except Exception as e:
            return htmx_message(request, "danger", f"Server Error: {str(e)}")

    return redirect('officer:group-list')

@require_POST
@login_required
def delete_group(request, group_id):
    profile = get_object_or_404(FarmerProfile, id=group_id)
    group_name = profile.user.first_name
    profile.user.delete() 
    
    groups = FarmerProfile.objects.select_related("user").filter(user__role="group")
    
    html = render_to_string("officer/partials/group_table.html", {"groups": groups}, request=request)
    msg_html = render_to_string("officer/partials/messages.html", {
        "message_type": "info", 
        "message_text": f"Group '{group_name}' deleted."
    }, request=request)
    
    return HttpResponse(html + msg_html)

# --- HELPER FOR HTMX ERRORS ---
def htmx_message(request, type, text):
    return render(request, "officer/partials/messages.html", {
        "message_type": type,
        "message_text": text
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
    paginator = Paginator(scheme_list, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        "schemes": page_obj,  # 'schemes' is now a Page object
    }

    if request.headers.get('HX-Request'):
        return render(request, "officer/partials/scheme_table.html", context)

    return render(request, "officer/schemes.html", context)



@login_required
def scheme_detail_and_scan(request, pk):
    scheme = get_object_or_404(Scheme, pk=pk)
    
    if request.method == "POST":
        # 1. Handle Barcode Enrollment
        if 'barcode_data' in request.POST:
            scanned_phone = request.POST.get('barcode_data')
            try:
                profile = FarmerProfile.objects.get(phone=scanned_phone)
                EnrollmentDetail.objects.get_or_create(scheme=scheme, farmer=profile.user)
                messages.success(request, f"Farmer {profile.user.username} enrolled successfully!")
            except FarmerProfile.DoesNotExist:
                messages.error(request, "No farmer found with this phone number.")
            return redirect('officer:scheme-detail', pk=pk)

        # 2. Handle AJAX Cost Updates
        enroll_id = request.POST.get('enrollment_id')
        field = request.POST.get('field')
        value = request.POST.get('value', 0)
        
        if enroll_id and field:
            enrollment = get_object_or_404(EnrollmentDetail, id=enroll_id, scheme=scheme)
            setattr(enrollment, field, value)
            enrollment.save()
            return JsonResponse({'status': 'success'})

    # Fetch enrollments for the table
    enrollments = EnrollmentDetail.objects.filter(scheme=scheme).select_related('farmer', 'farmer__farmerprofile')
    
    totals = enrollments.aggregate(
            total_seed=Sum('seed_cost'),
            total_fym=Sum('fym_cost'),
            total_pandal=Sum('pandal_cost'),
            total_cultural=Sum('cultural_ops'),
            total_all_cost=Sum('total_cost'),
            total_pandal_sub=Sum('pandal_subsidy'),
            total_non_pandal_sub=Sum('non_pandal_subsidy'),
            total_all_subsidy=Sum('total_subsidy'),
        )

    for enrollment in enrollments:
        profile = getattr(enrollment.farmer, 'farmerprofile', None)
        if profile:
            # Decrypt Account Number
            try:
                enrollment.decrypted_account = decrypt_data(profile.account_no) if profile.account_no else "N/A"
            except Exception:
                enrollment.decrypted_account = "Error"

            # Decrypt IFSC Code
            try:
                enrollment.decrypted_ifsc = decrypt_data(profile.ifsc_code) if profile.ifsc_code else "N/A"
            except Exception:
                enrollment.decrypted_ifsc = "Error"
        else:
            enrollment.decrypted_account = "N/A"
            enrollment.decrypted_ifsc = "N/A"

    return render(request, 'officer/scheme_detail.html', {
        'scheme': scheme,
        'enrollments': enrollments
    })

@login_required
def export_scheme_farmers_excel(request, pk):
    scheme = get_object_or_404(Scheme, pk=pk)
    enrollments = EnrollmentDetail.objects.filter(scheme=scheme).select_related(
        'farmer', 'farmer__farmerprofile'
    ).prefetch_related('farmer__farmerplot_set')

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Appendix_II_Report"

    # --- 1. STYLES ---
    title_font_bold = Font(name='Arial', size=11, bold=True)
    normal_font = Font(name='Arial', size=10)
    header_font_bold = Font(name='Arial', size=10, bold=True)
    center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    border_style = Border(
        left=Side(style='thin'), right=Side(style='thin'), 
        top=Side(style='thin'), bottom=Side(style='thin')
    )

    # --- 2. OFFICIAL TOP HEADER ---
    ws.merge_cells('A1:O1')
    ws['A1'] = "Appendix II"
    ws['A1'].font = title_font_bold
    ws['A1'].alignment = Alignment(horizontal="right")

    ws.merge_cells('A2:O2')
    ws['A2'] = "FORMAT FOR SUBMITTING CLAIMS TO THE ASSISTANT DIRECTORS OF AGRICULTURE BY AGRICULTURAL OFFICERS"
    ws['A2'].font = title_font_bold
    ws['A2'].alignment = center_align

    ws.merge_cells('A3:O3')
    ws['A3'] = "Name of the Krishi Bhavan : Nedumkunnam           Name of the Block : Vazhoor                                     Name of the District: Kottayam"
    ws['A3'].font = header_font_bold
    ws['A3'].alignment = center_align

    ws.merge_cells('A4:O4')
    ws['A4'] = f"NAME OF THE SCHEME: {scheme.title.upper()} – 2022-23"
    ws['A4'].font = header_font_bold
    ws['A4'].alignment = center_align

    # --- 3. TABLE HEADERS (Row 5 & 6) ---
    headers = [
        'SL NO', 'NAME AND ADDRESS OF FARMERS', 'Area in cent', 'Survey NO', 
        'Seed cost', 'Cost of FYM', 'Cost of pandal', 'Cultural Operations', 
        'Total cost', 'Pandal subsidy', 'Non pandal subsidy', 'Total Subsidy', 
        'Account No', 'Bank and Branch', 'IFS Code'
    ]
    ws.append(headers) 
    for cell in ws[5]:
        cell.font = header_font_bold
        cell.alignment = center_align
        cell.border = border_style

    col_numbers = [i for i in range(1, 16)]
    ws.append(col_numbers) 
    for cell in ws[6]:
        cell.font = normal_font
        cell.alignment = center_align
        cell.border = border_style

    # Initialize totals
    t_seed = t_fym = t_pandal = t_cultural = t_cost = t_p_sub = t_np_sub = t_total_sub = 0

    # --- 4. DATA ROWS ---
    for idx, en in enumerate(enrollments, start=1):
        user = en.farmer
        profile = getattr(user, 'farmerprofile', None)
        plot = user.farmerplot_set.first() 
        
        t_seed += en.seed_cost
        t_fym += en.fym_cost
        t_pandal += en.pandal_cost
        t_cultural += en.cultural_ops
        t_cost += en.total_cost
        t_p_sub += en.pandal_subsidy
        t_np_sub += en.non_pandal_subsidy
        t_total_sub += en.total_subsidy

        try:
            u_account = decrypt_data(profile.account_no) if profile and profile.account_no else ""
            u_ifsc = decrypt_data(profile.ifsc_code) if profile and profile.ifsc_code else ""
        except Exception:
            u_account = getattr(profile, 'account_no', "")
            u_ifsc = getattr(profile, 'ifsc_code', "")

        u_name = user.get_full_name() or user.username or ""
        u_address = getattr(profile, 'address', "") or ""
        name_addr = f"{u_name.upper()}\n{u_address}"

        row_data = [
            idx, name_addr, getattr(plot, 'area', 0), getattr(plot, 'survey_number', ""),
            en.seed_cost, en.fym_cost, en.pandal_cost, en.cultural_ops, en.total_cost,
            en.pandal_subsidy, en.non_pandal_subsidy, en.total_subsidy,
            str(u_account), # Stringified for formatting below
            f"{getattr(profile, 'bank_name', '')}\n{getattr(profile, 'branch', '')}".upper(), 
            str(u_ifsc).upper()
        ]
        
        ws.append(row_data)
        curr_row = ws.max_row
        for i, cell in enumerate(ws[curr_row], 1):
            cell.border = border_style
            cell.alignment = center_align
            # Force Account No (Column 13) to be Text to avoid scientific notation
            if i == 13:
                cell.number_format = '@'

    # --- 5. TOTALS ROW ---
    total_row = ["", "TOTAL", "", "", t_seed, t_fym, t_pandal, t_cultural, t_cost, t_p_sub, t_np_sub, t_total_sub, "", "", ""]
    ws.append(total_row)
    for cell in ws[ws.max_row]:
        cell.font = header_font_bold
        cell.border = border_style
        cell.alignment = center_align

    # --- 6. AUTO-ADJUST & PRINT SETUP ---
    ws.column_dimensions['B'].width = 40 # Name and Address needs space
    ws.column_dimensions['M'].width = 20 # Account No
    ws.column_dimensions['N'].width = 30 # Bank/Branch
    
    # Print Setup (Landscape, Fit to 1 page wide)
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0 # Automatic height

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="Appendix_II_Scheme_{scheme.pk}.xlsx"'
    wb.save(response)
    return response


# @login_required
# def export_scheme_farmers_excel(request, pk):
#     scheme = get_object_or_404(Scheme, pk=pk)
#     enrollments = EnrollmentDetail.objects.filter(scheme=scheme).select_related(
#         'farmer', 'farmer__farmerprofile'
#     ).prefetch_related('farmer__farmerplot_set')

#     wb = openpyxl.Workbook()
#     ws = wb.active
#     ws.title = "Appendix_II_Report"

#     # --- 1. STYLES ---
#     title_font_bold = Font(name='Arial', size=11, bold=True)
#     normal_font = Font(name='Arial', size=10)
#     header_font_bold = Font(name='Arial', size=10, bold=True)
#     center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
#     border_style = Border(
#         left=Side(style='thin'), right=Side(style='thin'), 
#         top=Side(style='thin'), bottom=Side(style='thin')
#     )

#     # --- 2. OFFICIAL TOP HEADER (Rows 1-4) ---
#     ws.merge_cells('A1:O1')
#     ws['A1'] = "Appendix II"
#     ws['A1'].font = title_font_bold
#     ws['A1'].alignment = Alignment(horizontal="right")

#     ws.merge_cells('A2:O2')
#     ws['A2'] = "FORMAT FOR SUBMITTING CLAIMS TO THE ASSISTANT DIRECTORS OF AGRICULTURE BY AGRICULTURAL OFFICERS"
#     ws['A2'].font = title_font_bold
#     ws['A2'].alignment = center_align

#     ws.merge_cells('A3:O3')
#     ws['A3'] = "Name of the Krishi Bhavan : Nedumkunnam           Name of the Block : Vazhoor                                     Name of the District: Kottayam"
#     ws['A3'].font = header_font_bold
#     ws['A3'].alignment = center_align

#     ws.merge_cells('A4:O4')
#     ws['A4'] = f"NAME OF THE SCHEME: {scheme.title.upper()} – 2022-23"
#     ws['A4'].font = header_font_bold
#     ws['A4'].alignment = center_align

#     # --- 3. TABLE HEADERS (Row 5) ---
#     headers = [
#         'SL NO', 'NAME AND ADDRESS OF FARMERS', 'Area in cent', 'Survey NO', 
#         'Seed cost', 'Cost of FYM', 'Cost of pandal', 'Cultural Operations', 
#         'Total cost', 'Pandal subsidy', 'Non pandal subsidy', 'Total Subsidy', 
#         'Account No', 'Bank and Branch', 'IFS Code'
#     ]
#     ws.append(headers) 
#     for cell in ws[5]:
#         cell.font = header_font_bold
#         cell.alignment = center_align
#         cell.border = border_style

#     # --- 4. COLUMN NUMBERS (Row 6) ---
#     col_numbers = [i for i in range(1, 16)]
#     ws.append(col_numbers) 
#     for cell in ws[6]:
#         cell.font = normal_font
#         cell.alignment = center_align
#         cell.border = border_style

#     # Initialize totals
#     t_seed = t_fym = t_pandal = t_cultural = t_cost = t_p_sub = t_np_sub = t_total_sub = 0

#     # --- 5. DATA ROWS (Row 7 onwards) ---
#     for idx, en in enumerate(enrollments, start=1):
#         user = en.farmer
#         profile = getattr(user, 'farmerprofile', None)
#         plot = user.farmerplot_set.first() 
        
#         # Accumulate totals
#         t_seed += en.seed_cost
#         t_fym += en.fym_cost
#         t_pandal += en.pandal_cost
#         t_cultural += en.cultural_ops
#         t_cost += en.total_cost
#         t_p_sub += en.pandal_subsidy
#         t_np_sub += en.non_pandal_subsidy
#         t_total_sub += en.total_subsidy

#         # Decryption with Safety
#         try:
#             u_account = decrypt_data(profile.account_no) if profile and profile.account_no else ""
#             u_ifsc = decrypt_data(profile.ifsc_code) if profile and profile.ifsc_code else ""
#         except Exception:
#             u_account = getattr(profile, 'account_no', "")
#             u_ifsc = getattr(profile, 'ifsc_code', "")

#         u_name = user.get_full_name() or user.username or ""
#         u_address = getattr(profile, 'address', "") or ""
#         name_addr = f"{u_name}\n{u_address}"

#         row_data = [
#             idx, name_addr.upper(), getattr(plot, 'area', 0) or 0, getattr(plot, 'survey_number', "") or "",
#             en.seed_cost, en.fym_cost, en.pandal_cost, en.cultural_ops, en.total_cost,
#             en.pandal_subsidy, en.non_pandal_subsidy, en.total_subsidy,
#             f" {u_account}", f"{getattr(profile, 'bank_name', '')}\n{getattr(profile, 'branch', '')}".upper(), str(u_ifsc).upper()
#         ]
        
#         ws.append(row_data)
#         for cell in ws[ws.max_row]:
#             cell.border = border_style
#             cell.alignment = center_align

#     # --- 6. ADD TOTALS ROW ---
#     total_row = [
#         "", "TOTAL", "", "",  # Totals in Name column (Index 2), Area and Survey empty
#         t_seed, t_fym, t_pandal, t_cultural, t_cost, 
#         t_p_sub, t_np_sub, t_total_sub, 
#         "", "", "" # Account, Bank, IFSC empty
#     ]
#     ws.append(total_row)
    
#     # Style the Total Row
#     for cell in ws[ws.max_row]:
#         cell.font = header_font_bold
#         cell.border = border_style
#         cell.alignment = center_align

#     # --- 7. AUTO-ADJUST WIDTHS ---
#     for i, col in enumerate(ws.columns, 1):
#         column_letter = get_column_letter(i)
#         max_length = 0
#         for cell in col:
#             if cell.row <= 4: continue 
#             try:
#                 if cell.value:
#                     lines = str(cell.value).split('\n')
#                     length = max(len(line) for line in lines)
#                     if length > max_length: max_length = length
#             except: pass
        
#         if i == 2: 
#             ws.column_dimensions[column_letter].width = 35
#         elif i == 14: 
#             ws.column_dimensions[column_letter].width = 25
#         else:
#             ws.column_dimensions[column_letter].width = max_length + 4 if max_length > 5 else 10

#     response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
#     response['Content-Disposition'] = f'attachment; filename="Appendix_II_{scheme.pk}.xlsx"'
#     wb.save(response)
#     return response

@login_required
def remove_farmer_from_scheme(request, scheme_id, farmer_id):
    scheme = get_object_or_404(Scheme, id=scheme_id)
    # We use get_user_model() to handle the custom User model defined in your accounts app
    User = get_user_model()
    farmer = get_object_or_404(User, id=farmer_id)
    
    if request.method == "POST":
        scheme.enrolled_farmers.remove(farmer)
        messages.success(request, f"Farmer {farmer.username} removed from {scheme.title}.")
    
    return redirect('officer:scheme-detail', pk=scheme_id)

@login_required
def notification_list(request):
    # Get latest first
    notif_list = Notification.objects.all().order_by('-created_at')
    
    # Pagination: 20 per page
    paginator = Paginator(notif_list, 10)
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
    # 1. Stats
    total_crops = Crop.objects.count()
    unique_crops = Crop.objects.values('crop_name').distinct().count()
    ward_stats = Crop.objects.values('plot__ward_no').annotate(count=Count('id')).order_by('plot__ward_no')

    # 2. Tab 1: Grouped Crop/Ward Summary
    grouped_qs = Crop.objects.values('crop_name', 'plot__ward_no').annotate(
        total_plants=Sum('number_of_plants'),
        farmer_count=Count('plot__farmer', distinct=True)
    ).order_by('crop_name')
    
    paginator_crops = Paginator(grouped_qs, 10)
    crops = paginator_crops.get_page(request.GET.get('page_crops'))

    # 3. Tab 2: Farmer-wise List (Paginated)
    # We fetch the actual User objects so we can access .farmerprofile and .crops
    farmers_qs = User.objects.filter(role='farmer', farmerplot__crops__isnull=False).distinct().prefetch_related(
    'farmerplot_set__crops'
    ).order_by('username')
    
    paginator_farmers = Paginator(farmers_qs, 5)
    farmers = paginator_farmers.get_page(request.GET.get('page_farmers'))

    return render(request, "officer/crops.html", {
        "crops": crops,         # Grouped data for Overview
        "farmers": farmers,     # User objects for Farmer Directory
        "total_crops": total_crops,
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
from django.core.paginator import Paginator
from django.utils import timezone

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
        )
        return redirect(request.path)
    
    today = timezone.now().date()
    current_month = today.month
    current_year = today.year

    # 1. Fetch Today's Visits (Keep this un-paginated)
    todays_visits = FieldVisit.objects.filter(
        officer=request.user, 
        visit_date=today
    )

    # 2. Fetch This Month's Visits for Pagination
    visits_list = FieldVisit.objects.filter(
        officer=request.user,
        visit_date__month=current_month,
        visit_date__year=current_year
    ).order_by('-visit_date', '-visit_time')

    # 3. Pagination Logic
    paginator = Paginator(visits_list, 10) # 10 records per page
    page_number = request.GET.get('page')
    monthly_visits = paginator.get_page(page_number)

    return render(request, "officer/schedule_visit.html", {
        "todays_visits": todays_visits,
        "monthly_visits": monthly_visits, # This is now a Page object
    })

# @login_required
# def add_farmer(request):
#     if request.method == "POST":
#         farmer_id = request.POST.get('farmer_id')
#         first_name = request.POST.get('first_name')
#         last_name = request.POST.get('last_name')
#         email = request.POST.get('email') 
#         phone = request.POST.get('phone') 

#         if farmer_id:
#             # --- EDIT MODE ---
#             farmer = FarmerProfile.objects.get(id=farmer_id)
#             user = farmer.user
#             user.first_name = first_name
#             user.last_name = last_name
#             user.email = email  
#             user.username = phone 
#             user.save()

#             farmer.phone = phone
#             farmer.age = request.POST.get('age')
#             farmer.caste = request.POST.get('caste')
#             farmer.address = request.POST.get('address')
#             farmer.save()
#             messages.success(request, "Farmer updated successfully.")
        
#         else:
#             # --- ADD MODE ---
#             # Check if a user with this phone already exists to avoid errors
#             if User.objects.filter(username=phone).exists():
#                 messages.error(request, "A farmer with this phone number is already registered.")
#                 return redirect('officer:farmer-list')

#             user = User.objects.create_user(
#                 username=phone,
#                 password=phone, 
#                 first_name=first_name,
#                 last_name=last_name,
#                 email=email, 
#                 role='farmer'
#             )
#             FarmerProfile.objects.create(
#                 user=user, 
#                 phone=phone, 
#                 age=request.POST.get('age') or None, 
#                 caste=request.POST.get('caste'), 
#                 address=request.POST.get('address')
#             )

#         return redirect('officer:farmer-list')

from apps.accounts.utils import encrypt_data # Assuming this exists based on your model

@login_required
def add_farmer(request):
    if request.method == "POST":
        farmer_id = request.POST.get('farmer_id')
        phone = request.POST.get('phone')
        
        # Validation: Phone must be 10 digits
        if not phone or len(phone) < 10:
            return render_to_string_partial_msg(request, "danger", "Invalid phone number.")

        try:
            # Common Fields
            data = {
                'first_name': request.POST.get('first_name'),
                'last_name': request.POST.get('last_name'),
                'email': request.POST.get('email'),
                'gender': request.POST.get('gender'),
                'age': request.POST.get('age') or None,
                'caste': request.POST.get('caste'),
                'house_number': request.POST.get('house_number'),
                'address': request.POST.get('address'),
                'bank_name': request.POST.get('bank_name'),
                'branch': request.POST.get('branch'),
                # Encrypting sensitive data
                'ifsc_code': encrypt_data(request.POST.get('ifsc_code').upper()),
                'account_no': encrypt_data(request.POST.get('account_no')),
            }

            if farmer_id:
                # --- EDIT MODE ---
                farmer = get_object_or_404(FarmerProfile, id=farmer_id)
                user = farmer.user
                
                # Update User
                user.first_name = data['first_name']
                user.last_name = data['last_name']
                user.email = data['email']
                user.username = phone
                user.save()

                # Update Profile
                for field, value in data.items():
                    if field not in ['first_name', 'last_name', 'email']:
                        setattr(farmer, field, value)
                farmer.phone = phone
                farmer.save()
                msg = f"Updated {user.get_full_name()}."
            
            else:
                # --- ADD MODE ---
                if User.objects.filter(username=phone).exists():
                    return render_to_string_partial_msg(request, "danger", "Phone already registered.")

                # Automated Password: First 4 digits
                auto_password = phone[:4]

                user = User.objects.create_user(
                    username=phone,
                    password=auto_password,
                    first_name=data['first_name'],
                    last_name=data['last_name'],
                    email=data['email'],
                    role='farmer'
                )
                
                FarmerProfile.objects.create(
                    user=user,
                    phone=phone,
                    gender=data['gender'],
                    age=data['age'],
                    caste=data['caste'],
                    house_number=data['house_number'],
                    address=data['address'],
                    bank_name=data['bank_name'],
                    branch=data['branch'],
                    ifsc_code=data['ifsc_code'],
                    account_no=data['account_no']
                )
                msg = f"Registered {user.get_full_name()}. Password: {auto_password}"

            # Return updated list and success message
            farmers = User.objects.filter(role='farmer').order_by('-date_joined')
            return HttpResponse(
                render_to_string('officer/partials/farmer_cards.html', {'farmers': farmers}, request=request) +
                render_to_string('officer/partials/messages.html', {'message_type': 'success', 'message_text': msg}, request=request)
            )

        except Exception as e:
            return render_to_string_partial_msg(request, "danger", f"Error: {str(e)}")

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

@require_POST
def delete_kart_item(request, pk):
    item = get_object_or_404(EkartItem, pk=pk)
    item.delete()
    return HttpResponse("")


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from apps.chatbot.models import ChatMessage
from django.contrib import messages


def officer_plot_modal(request, farmer_id):
    plots = FarmerPlot.objects.filter(farmer_id=farmer_id)
    return render(request, "partials/officer_plot_modal.html", {
        "plots": plots,
        "farmer_id": farmer_id
    })
from django.shortcuts import render
from django.urls import reverse
from django.http import HttpResponse
from django.shortcuts import render
from django.utils.translation import gettext as _
from django.urls import reverse

def download_form_check(request, farmer_id):
    plots = FarmerPlot.objects.filter(farmer_id=farmer_id) # Ensure field name is correct
    
    if not plots.exists():
        return render(request, "officer/partials/officer_error_modal.html", {
            "message": "This farmer has no plots added!"
        })

    # If you have logic here that uses 'reverse', update it:
    # download_url = reverse('direct_pdf_download') + f"?farmer_id={farmer_id}..."
    
    return render(request, "officer/partials/officer_plot_modal.html", {
        "plots": plots,
        "farmer_id": farmer_id
    })
# Inside views.py
@login_required
def chat_queries_list(request):
    # Fetch all user queries sent to the officer
    queries = ChatMessage.objects.filter(is_to_officer=True).order_by('is_replied', '-created_at')
    
    # We will attach the reply to each query object manually for the template
    for query in queries:
        if query.is_replied:
            # The reply is the FIRST message from an 'officer' to this 'user' 
            # created AFTER the original query
            query.officer_reply = ChatMessage.objects.filter(
                user=query.user,
                role='officer',
                created_at__gt=query.created_at
            ).first()
            
    return render(request, 'officer/chat_queries.html', {
        'queries': queries
    })
from django.utils.timezone import localtime
@login_required
def reply_to_query(request, message_id):
    original_msg = get_object_or_404(ChatMessage, id=message_id, is_to_officer=True)
    
    if request.method == "POST":
        reply_text = request.POST.get('reply_message').strip()
        # CAPTURE THE FILE HERE
        attachment = request.FILES.get('attachment')
        
        if reply_text:
            user_time = localtime(original_msg.created_at).strftime('%d %b, %I:%M %p')
            
            formatted_message = f"""
                <div class="reply-context">
                    <small class="context-label">നിങ്ങളുടെ ചോദ്യം ({user_time}):</small>
                    <p class="quoted-text">"{original_msg.message}"</p>
                </div>
                <div class="officer-response">
                    {reply_text}
                </div>
            """
            
            # PASS THE FILE TO THE CREATE METHOD
            ChatMessage.objects.create(
                user=original_msg.user,
                role="officer",
                message=formatted_message,
                file=attachment,  # <--- This was missing
                is_replied=True
            )
            
            original_msg.is_replied = True
            original_msg.save()
            
    return redirect('officer:chat-queries')

import os
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.core.files.base import ContentFile
from django.contrib import messages
from .models import GalleryItem
from PIL import Image
from io import BytesIO

def compress_image(image_field):
    """Dynamically adjusts quality to hit the 200-300KB target."""
    img = Image.open(image_field)
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # We start with a high quality and drop it if the file is too large
    quality = 85
    output = BytesIO()
    
    while True:
        output.seek(0)
        output.truncate(0)
        img.save(output, format='JPEG', quality=quality, optimize=True)
        size_kb = output.tell() / 1024
        
        # If size is good or quality is too low to drop further, break
        if size_kb <= 300 or quality <= 20:
            break
        quality -= 5  # Reduce quality by 5% increments
        
    return ContentFile(output.getvalue(), name=image_field.name)

@login_required
def gallery_management(request):
    if request.method == "POST":
        title = request.POST.get('title')
        description = request.POST.get('description', '')  # Added description
        media_type = request.POST.get('media_type')
        video_url = request.POST.get('video_url')
        image_file = request.FILES.get('image')

        # Basic validation
        if media_type == 'image' and not image_file:
            messages.error(request, "Please upload an image.")
        elif media_type == 'video' and not video_url:
            messages.error(request, "Please provide a YouTube URL.")
        else:
            item = GalleryItem(
                title=title, 
                description=description, 
                media_type=media_type
            )
            
            if media_type == 'image' and image_file:
                item.image = compress_image(image_file)
                item.video_url = None # Ensure video URL is empty
            else:
                item.video_url = video_url
                item.image = None # Ensure no image for video type
            
            item.save()
            messages.success(request, f"'{item.title}' added successfully!")
            return redirect('officer:gallery_management')

    # Listing
    items_list = GalleryItem.objects.all()
    paginator = Paginator(items_list, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'officer/gallery/management.html', {'page_obj': page_obj})

@login_required
def gallery_item_management(request, id):
    item = get_object_or_404(GalleryItem, id=id)
    
    if request.method == "POST":
        item.title = request.POST.get('title')
        item.description = request.POST.get('description', '')
        old_type = item.media_type
        item.media_type = request.POST.get('media_type')
        
        if item.media_type == 'video':
            item.video_url = request.POST.get('video_url')
            # If switching from image to video, delete the old image file
            if old_type == 'image' and item.image:
                item.image.delete(save=False)
        else:
            new_image = request.FILES.get('image')
            if new_image:
                # Delete old file before saving new one
                if item.image:
                    item.image.delete(save=False)
                item.image = compress_image(new_image)
            item.video_url = None

        item.save()
        messages.success(request, "Item updated successfully!")
        return redirect('officer:gallery_management')
    
    return render(request, 'officer/gallery/edit_item.html', {'item': item})

@login_required
def delete_gallery_item(request, id):
    item = get_object_or_404(GalleryItem, id=id)
    # This deletes the actual file from storage and the record from DB
    if item.image:
        item.image.delete(save=False)
    item.delete()
    return redirect('officer:gallery_management')