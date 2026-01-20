from django.contrib import admin
from .models import FarmerPlot,Crop
from django.contrib.admin import RelatedOnlyFieldListFilter


# admin.site.register(FarmerPlot)
# admin.site.register(Crop)

@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    search_fields = [
        'crop_name',
        'plot__farmer__username',
        'plot__farmer__first_name',
        'plot__farmer__last_name',
        'plot__farmer__email',
    ]

    list_filter = [
        'plot__farmer',
        'planting_date',
        'harvest_date',
        'crop_name',
        'plot',
    ]

@admin.register(FarmerPlot)
class FarmerPlotAdmin(admin.ModelAdmin):
    search_fields = [
        'ward_no',
        'survey_block',
        'survey_number',
        'sub_survey_block',
        'farmer__username',
    ]
    list_filter = [
        'farmer',
        'area',
        'ward_no',
    ]
