from django.db import models

class WeatherHistory(models.Model):
    date = models.DateField(auto_now_add=True)
    region = models.CharField(max_length=50, default="Midland") # Nedumkunnam is Midland
    temp = models.FloatField()
    humidity = models.FloatField()
    rainfall = models.FloatField(default=0.0)
    condition=models.CharField(max_length=50,blank=True)
    wind_speed=models.FloatField()
    icon_code=models.CharField(max_length=40,blank=True,default="https://openweathermap.org/img/wn/02d@2x.png",null=True)

    # Soil parameters are required for the model. 
    # We set defaults, but you could create a form for farmers to update these.
    soil_ph = models.FloatField(default=6.0)
    nitrogen = models.FloatField(default=150.0)
    phosphorus = models.FloatField(default=50.0)
    potassium = models.FloatField(default=180.0)

    class Meta:
        ordering = ['-date'] # Newest first

    def __str__(self):
        return f"{self.date} - {self.temp}°C"