from .models import Notification,GalleryItem,CashMemo,Scheme
from django.utils.html import format_html
from django.contrib import admin, messages
from django.db import IntegrityError
from django.utils.timezone import now
import openpyxl
from django.http import HttpResponse
from django.urls import path
from django import forms


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "created_at")
    search_fields = ("title",)
    list_filter = ("created_at",)



@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    # Display the media type and the appropriate thumbnail in the list view
    list_display = ("thumbnail", "title", "media_type", "uploaded_at")
    list_filter = ("media_type", "uploaded_at")
    readonly_fields = ("thumbnail",)
    
    fieldsets = (
        (None, {
            'fields': ('title', 'media_type', 'thumbnail')
        }),
        ('Image Content', {
            'fields': ('image',),
            'classes': ('group-image',),
        }),
        ('Video Content', {
            'fields': ('video_url',),
            'classes': ('group-video',),
        }),
    )

    def thumbnail(self, obj):
        if obj.media_type == 'image' and obj.image:
            return format_html(
                '<img src="{}" style="height:60px; border-radius:8px; border: 1px solid #ddd;" />',
                obj.image.url
            )
        elif obj.media_type == 'video' and obj.youtube_id:
            return format_html(
                '<img src="https://img.youtube.com/vi/{}/mqdefault.jpg" style="height:60px; border-radius:8px;" />',
                obj.youtube_id
            )
        return "No Preview"

    thumbnail.short_description = "Media Preview"

    # 2. Add dynamic field toggling
    class Media:
        js = ('admin/js/gallery_admin.js',)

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

    list_display = (
        "date",
        "officer",
        "opening_cash",
        "closing_cash",
        "difference",
        "status",
    )

    list_filter = ("is_closed", "date")
    search_fields = ("officer__username",)
    ordering = ("-date",)

    # editable only before closing
    def get_readonly_fields(self, request, obj=None):
        if obj and obj.is_closed:
            return ("opening_cash", "closing_cash", "officer", "date")
        return ("officer", "date")

    # restrict data per user
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(officer=request.user)

    # auto-assign officer
    def save_model(self, request, obj, form, change):
        if not change:
            obj.officer = request.user
        super().save_model(request, obj, form, change)

    # visual helpers
    def status(self, obj):
        return "Closed" if obj.is_closed else "Open"
    status.short_description = "Status"

    def difference(self, obj):
        return obj.balance_difference()
    difference.short_description = "Difference"

    # 🔑 Export URL
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                "export/",
                self.admin_site.admin_view(self.export_view),
                name="cashmemo-export",
            ),
        ]
        return custom_urls + urls

    # 📊 Excel Export
    def export_view(self, request):
        qs = self.get_queryset(request)

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Cash Memo"

        ws.append([
            "Date",
            "Officer",
            "Opening Cash",
            "Closing Cash",
            "Difference",
            "Status"
        ])

        for obj in qs:
            ws.append([
                obj.date.strftime("%Y-%m-%d"),
                obj.officer.username,
                obj.opening_cash,
                obj.closing_cash or "",
                obj.balance_difference() or "",
                "Closed" if obj.is_closed else "Open"
            ])

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = "attachment; filename=cashmemo.xlsx"
        wb.save(response)
        return response


class SchemeAdminForm(forms.ModelForm):
    castes = forms.MultipleChoiceField(
        choices=Scheme.CASTE_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=True
    )

    class Meta:
        model = Scheme
        fields = "__all__"

    def clean_castes(self):
        castes = self.cleaned_data["castes"]

        if "all" in castes and len(castes) > 1:
            raise forms.ValidationError(
                "If 'All Castes' is selected, do not select other castes."
            )

        # store as comma-separated string
        return ",".join(castes)


@admin.register(Scheme)
class SchemeAdmin(admin.ModelAdmin):
    form = SchemeAdminForm
    list_display = ("title", "castes", "created_at")
