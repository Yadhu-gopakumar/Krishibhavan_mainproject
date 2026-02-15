from django.db import models

class MarketPrice(models.Model):
    state = models.CharField(max_length=50)
    district = models.CharField(max_length=50)
    market = models.CharField(max_length=50)
    commodity = models.CharField(max_length=100)
    variety = models.CharField(max_length=100)
    min_price = models.DecimalField(max_digits=10, decimal_places=2)
    max_price = models.DecimalField(max_digits=10, decimal_places=2)
    modal_price = models.DecimalField(max_digits=10, decimal_places=2)
    arrival_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Ensures we don't accidentally save the same record twice for the same day
        unique_together = ('market', 'commodity', 'variety', 'arrival_date')
        ordering = ['-arrival_date', 'commodity']

    def __str__(self):
        return f"{self.commodity} ({self.arrival_date})"