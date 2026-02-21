from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, HttpResponse
from allauth.mfa.utils import is_mfa_enabled
from apps.accounts.utils import decrypt_data
from .models import EnrollmentDetail, Scheme,Notification,CashMemo
from apps.accounts.models import FarmerProfile
from django.utils import timezone
from datetime import timedelta
from apps.farmer.models import Crop
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from .forms import SchemeForm,NotificationForm
from django.core.paginator import Paginator
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
import openpyxl
from openpyxl.utils import get_column_letter
from django.http import JsonResponse
from django.db.models import Sum
from django.contrib.auth import get_user_model


User = get_user_model()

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


# @login_required
# def scheme_detail_and_scan(request, pk):
#     scheme = get_object_or_404(Scheme, pk=pk)
    
#     if request.method == "POST":
#         # 1. Handle Barcode Scanning
#         if 'barcode_data' in request.POST:
#             scanned_phone = request.POST.get('barcode_data')
#             try:
#                 profile = FarmerProfile.objects.get(phone=scanned_phone)
#                 # This creates the entry in EnrollmentDetail
#                 EnrollmentDetail.objects.get_or_create(scheme=scheme, farmer=profile.user)
#                 messages.success(request, f"Farmer {profile.user.username} enrolled.")
#             except FarmerProfile.DoesNotExist:
#                 messages.error(request, "Farmer not found.")
#             return redirect('officer:scheme-detail', pk=pk)

#         # 2. Handle Saving Costs (AJAX)
#         enroll_id = request.POST.get('enrollment_id')
#         field = request.POST.get('field')
#         value = request.POST.get('value', 0)
        
#         if enroll_id and field:
#             enrollment = get_object_or_404(EnrollmentDetail, id=enroll_id, scheme=scheme)
#             # Basic calculation for Total Cost if needed
#             setattr(enrollment, field, value)
#             enrollment.save()
#             return JsonResponse({'status': 'success'})

#     # Get the EnrollmentDetail objects so we have access to the costs
#     enrollments = EnrollmentDetail.objects.filter(scheme=scheme).select_related('farmer', 'farmer__farmerprofile')
    
#     return render(request, 'officer/scheme_detail.html', {
#         'scheme': scheme,
#         'enrollments': enrollments
#     })

# @login_required
# def export_scheme_farmers_excel(request, pk):
#     scheme = get_object_or_404(Scheme, pk=pk)
#     # Using prefetch_related for farmerplot_set to avoid N+1 query issues
#     farmers = scheme.enrolled_farmers.all().select_related('farmerprofile').prefetch_related('farmerplot_set')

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
#     ws['A4'] = "NAME OF THE SCHEME: VDP  STAGGERED CLUSTER (Pandal & Non Pandal) – 2022-23"
#     ws['A4'].font = header_font_bold
#     ws['A4'].alignment = center_align

#     # --- 3. TABLE HEADERS (Row 5) ---
#     headers = [
#         'SL NO', 'NAME AND ADDRESS OF FARMERS', 'Area in cent', 'Survey NO', 
#         ' Seed cost', 'Cost of FYM', 'Cost of pandal', 'Cultural Operations', 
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

#     # --- 5. DATA ROWS (Row 7 onwards) ---
#     for idx, user in enumerate(farmers, start=1):
#         profile = getattr(user, 'farmerprofile', None)
#         plot = user.farmerplot_set.first() 
        
#         # --- SAFE DATA RETRIEVAL ---
#         u_name = user.get_full_name() or user.username or ""
#         u_address = getattr(profile, 'address', "") or ""
#         name_addr = f"{u_name}\n{u_address}"
        
#         b_name = getattr(profile, 'bank_name', "") or ""
#         b_branch = getattr(profile, 'branch', "") or ""
#         bank_info = f"{b_name}\n{b_branch}"

#         # --- DECRYPTION WITH NULL SAFETY ---
#         # If decryption fails or data is missing, we fall back to an empty string ""
#         try:
#             raw_acc = decrypt_data(profile.account_no) if profile and profile.account_no else ""
#             u_account = str(raw_acc or "")
#         except Exception:
#             u_account = ""

#         try:
#             raw_ifsc = decrypt_data(profile.ifsc_code) if profile and profile.ifsc_code else ""
#             u_ifsc = str(raw_ifsc or "")
#         except Exception:
#             u_ifsc = ""

#         row_data = [
#             idx,
#             name_addr.upper(),
#             getattr(plot, 'area', 0) or 0,
#             getattr(plot, 'survey_number', "") or "",
#             '', '', '', '', '', '', '', '', # Blank Subsidy Columns
#             f" {u_account}", # Space prefix preserves account formatting in Excel
#             bank_info.upper(),
#             u_ifsc.upper() # Guaranteed string now
#         ]
#         ws.append(row_data)
        
#         for cell in ws[ws.max_row]:
#             cell.border = border_style
#             cell.alignment = Alignment(vertical="center", wrap_text=True)

#     # --- 6. AUTO-ADJUST WIDTHS ---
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

    # --- 2. OFFICIAL TOP HEADER (Rows 1-4) ---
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

    # --- 3. TABLE HEADERS (Row 5) ---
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

    # --- 4. COLUMN NUMBERS (Row 6) ---
    col_numbers = [i for i in range(1, 16)]
    ws.append(col_numbers) 
    for cell in ws[6]:
        cell.font = normal_font
        cell.alignment = center_align
        cell.border = border_style

    # Initialize totals
    t_seed = t_fym = t_pandal = t_cultural = t_cost = t_p_sub = t_np_sub = t_total_sub = 0

    # --- 5. DATA ROWS (Row 7 onwards) ---
    for idx, en in enumerate(enrollments, start=1):
        user = en.farmer
        profile = getattr(user, 'farmerprofile', None)
        plot = user.farmerplot_set.first() 
        
        # Accumulate totals
        t_seed += en.seed_cost
        t_fym += en.fym_cost
        t_pandal += en.pandal_cost
        t_cultural += en.cultural_ops
        t_cost += en.total_cost
        t_p_sub += en.pandal_subsidy
        t_np_sub += en.non_pandal_subsidy
        t_total_sub += en.total_subsidy

        # Decryption with Safety
        try:
            u_account = decrypt_data(profile.account_no) if profile and profile.account_no else ""
            u_ifsc = decrypt_data(profile.ifsc_code) if profile and profile.ifsc_code else ""
        except Exception:
            u_account = getattr(profile, 'account_no', "")
            u_ifsc = getattr(profile, 'ifsc_code', "")

        u_name = user.get_full_name() or user.username or ""
        u_address = getattr(profile, 'address', "") or ""
        name_addr = f"{u_name}\n{u_address}"

        row_data = [
            idx, name_addr.upper(), getattr(plot, 'area', 0) or 0, getattr(plot, 'survey_number', "") or "",
            en.seed_cost, en.fym_cost, en.pandal_cost, en.cultural_ops, en.total_cost,
            en.pandal_subsidy, en.non_pandal_subsidy, en.total_subsidy,
            f" {u_account}", f"{getattr(profile, 'bank_name', '')}\n{getattr(profile, 'branch', '')}".upper(), str(u_ifsc).upper()
        ]
        
        ws.append(row_data)
        for cell in ws[ws.max_row]:
            cell.border = border_style
            cell.alignment = center_align

    # --- 6. ADD TOTALS ROW ---
    total_row = [
        "", "TOTAL", "", "",  # Totals in Name column (Index 2), Area and Survey empty
        t_seed, t_fym, t_pandal, t_cultural, t_cost, 
        t_p_sub, t_np_sub, t_total_sub, 
        "", "", "" # Account, Bank, IFSC empty
    ]
    ws.append(total_row)
    
    # Style the Total Row
    for cell in ws[ws.max_row]:
        cell.font = header_font_bold
        cell.border = border_style
        cell.alignment = center_align

    # --- 7. AUTO-ADJUST WIDTHS ---
    for i, col in enumerate(ws.columns, 1):
        column_letter = get_column_letter(i)
        max_length = 0
        for cell in col:
            if cell.row <= 4: continue 
            try:
                if cell.value:
                    lines = str(cell.value).split('\n')
                    length = max(len(line) for line in lines)
                    if length > max_length: max_length = length
            except: pass
        
        if i == 2: 
            ws.column_dimensions[column_letter].width = 35
        elif i == 14: 
            ws.column_dimensions[column_letter].width = 25
        else:
            ws.column_dimensions[column_letter].width = max_length + 4 if max_length > 5 else 10

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="Appendix_II_{scheme.pk}.xlsx"'
    wb.save(response)
    return response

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
