from django.db import models

class FarmerPlot(models.Model):
    farmer = models.ForeignKey('accounts.User', on_delete=models.CASCADE)

    ward_no = models.CharField(max_length=50)
    survey_block = models.CharField(max_length=50)
    survey_number = models.CharField(max_length=50)
    sub_survey_block = models.CharField(max_length=10)

    type_of_land = models.CharField(max_length=20)
    area = models.DecimalField(max_digits=6, decimal_places=2)
 
    location = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if hasattr(self.farmer, 'farmerprofile'):
            self.farmer.farmerprofile.save()
            
    def __str__(self):
        return f"Plot {self.id} - Ward {self.ward_no}"


class Crop(models.Model):
    plot = models.ForeignKey(
        FarmerPlot,
        on_delete=models.CASCADE,
        related_name="crops" 
    )

    crop_name = models.CharField(max_length=50)
    planting_date = models.DateField()
    harvest_date = models.DateField(null=True, blank=True)
    number_of_plants = models.PositiveIntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.crop_name} - Plot {self.plot.id}"
