from django.db import models

class FarmerPlot(models.Model):
    farmer = models.ForeignKey('accounts.User', on_delete=models.CASCADE)

    ward_no = models.PositiveIntegerField()
    survey_block = models.CharField(max_length=50)
    survey_number = models.CharField(max_length=50)
    sub_survey_block = models.CharField(max_length=10)

    type_of_land = models.CharField(max_length=20)
    area = models.DecimalField(max_digits=6, decimal_places=2)

    location = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Plot {self.id} - Ward {self.ward_no}"

class CropCultivation(models.Model):
    plot = models.ForeignKey(
        FarmerPlot,
        on_delete=models.CASCADE,
        related_name="crops"
    )

    crop_name = models.CharField(max_length=100)

    year = models.PositiveIntegerField()
    area_used = models.DecimalField(max_digits=6, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.crop_name} ({self.season} {self.year})"
