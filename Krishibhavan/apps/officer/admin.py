from .models import Notification,GalleryImage,CashMemo
from django.utils.html import format_html
from django.contrib import admin, messages
from django.db import IntegrityError

from django.utils.timezone import now


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "created_at")
    search_fields = ("title",)
    list_filter = ("created_at",)



@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ("thumbnail", "title", "uploaded_at")
    readonly_fields = ("thumbnail",)

    def thumbnail(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:60px;border-radius:4px;" />',
                obj.image.url
            )
        return "No Image"

    thumbnail.short_description = "Preview"


def export_cashmemo_excel(modeladmin, request, queryset):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Cash Memo"

    ws.append([
        "Date",
        "Officer",
        "Opening Cash",
        "Closing Cash",
        "Difference"
    ])

    for obj in queryset:
        ws.append([
            obj.date.strftime("%Y-%m-%d"),
            str(obj.officer),
            obj.opening_cash,
            obj.closing_cash,
            obj.balance_difference()
        ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = "attachment; filename=cash_memo.xlsx"

    wb.save(response)
    return response

export_cashmemo_excel.short_description = "⬇ Export selected to Excel"


@admin.register(CashMemo)
class CashMemoAdmin(admin.ModelAdmin):

    # Show ONLY two fields in the form
    fields = ("opening_cash", "closing_cash")

    list_display = (
        "date",
        "officer",
        "opening_cash",
        "closing_cash",
        "balance_difference",
    )

    ordering = ("-date",)

    # SHOW ONLY LOGGED-IN USER DATA
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # if request.user.is_superuser:
        #     return qs 
        return qs.filter(officer=request.user)

    # AUTO SET officer & HANDLE DUPLICATE
    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.officer = request.user

        try:
            super().save_model(request, obj, form, change)
        except IntegrityError:
            messages.error(
                request,
                "Cash memo for today already exists. Please edit the existing record."
            )

    # DISABLE ADD IF TODAY EXISTS
    def has_add_permission(self, request):
        today = now().date()
        return not CashMemo.objects.filter(
            officer=request.user,
            date=today
        ).exists()
