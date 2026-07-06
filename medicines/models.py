from django.db import models
# Create your models here.

from django.utils import timezone
from datetime import timedelta

class Medicine(models.Model):
    CATEGORY_CHOICES = [
        ('antibiotic', 'Antibiotic'),
        ('painkiller', 'Painkiller'),
        ('vitamin', 'Vitamin'),
        ('syrup', 'Syrup'),
        ('tablet', 'Tablet'),
        ('injection', 'Injection'),
        ('other', 'Other'),
    ]

    name             = models.CharField(max_length=200)
    category         = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    quantity         = models.IntegerField()
    price            = models.DecimalField(max_digits=10, decimal_places=2)
    manufacture_date = models.DateField()
    expiry_date      = models.DateField()
    supplier         = models.CharField(max_length=200)
    description      = models.TextField(blank=True)
    date_added       = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return self.expiry_date < timezone.now().date()

    def is_expiring_soon(self):
        soon = timezone.now().date() + timedelta(days=30)
        return self.expiry_date <= soon and not self.is_expired()

    def days_until_expiry(self):
        return (self.expiry_date - timezone.now().date()).days

    def status(self):
        if self.is_expired():
            return 'expired'
        elif self.is_expiring_soon():
            return 'expiring_soon'
        return 'good'

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['expiry_date']

