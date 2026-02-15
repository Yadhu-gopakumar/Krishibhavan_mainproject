from django.contrib import admin
from .models import FarmerPlot,Crop
from django.contrib.admin import RelatedOnlyFieldListFilter

from django.contrib.admin import SimpleListFilter
from django.contrib.auth import get_user_model
User = get_user_model()
from django.urls import reverse
from django.utils.html import format_html

class FarmerOnlyFilter(SimpleListFilter):
    title = "Farmer"
    parameter_name = "farmer"

    def lookups(self, request, model_admin):
        farmers = User.objects.filter(role="farmer")
        return [
            (f.id, f"{f.first_name} {f.last_name}".strip() or f.username)
            for f in farmers
        ]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(plot__farmer__id=self.value())
        return queryset


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):

    list_display = (
        "crop_name",
        "farmer_name",
        "plot",
        "planting_date",
        "harvest_date",
    )

    search_fields = [
        'crop_name',
        'plot__farmer__first_name',
        'plot__farmer__last_name',
        'plot__farmer__username',
    ]

    list_filter = [
        FarmerOnlyFilter,
        'planting_date',
        'harvest_date',
        'crop_name',
    ]

    
    def farmer_name(self, obj):
        farmer = obj.plot.farmer
        url = reverse("admin:accounts_user_change", args=[farmer.id])
        name = f"{farmer.first_name} {farmer.last_name}".strip() or farmer.username
        return format_html('<a href="{}">{}</a>', url, name)

    farmer_name.short_description = "Farmer"


    
@admin.register(FarmerPlot)
class FarmerPlotAdmin(admin.ModelAdmin):

    list_display = (
        "plot_display",
        "farmer_name",
        "ward_no",
        "survey_block",
        "survey_number",
        "area",
    )

    search_fields = [
        'ward_no',
        'survey_block',
        'survey_number',
        'sub_survey_block',
        'farmer__first_name',
        'farmer__last_name',
        'farmer__username',
    ]

    list_filter = [
        FarmerOnlyFilter,   
        'ward_no',
        'area',
    ]

    def farmer_name(self, obj):
        farmer = obj.farmer
        name = f"{farmer.first_name} {farmer.last_name}".strip()
        return name or farmer.username

    farmer_name.short_description = "Farmer"

    def plot_display(self, obj):
        return f"Plot #{obj.id}"

    plot_display.short_description = "Plot"
