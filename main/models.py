from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('cashier', 'Cashier'),
    )
    email = models.EmailField(unique=True)
    role = models.CharField("Role", max_length=20, choices=ROLE_CHOICES)
    phone = models.BigIntegerField(blank=True, null=True)
    phone2 = models.BigIntegerField(blank=True, null=True)
    is_activated = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.username} ({self.role})"


from django.utils import timezone

class Product(models.Model):
    CATEGORY_CHOICES = [
        ('laptops', 'Laptops'),
        ('desktops', 'Desktops'),
        ('projectors', 'Projectors'),
        ('printers', 'Printers'),
        ('scanners', 'Scanners'),
        ('accessories', 'Accessories'),
    ]

    CONDITION_CHOICES = [
        ('new', 'New'),
        ('slightly_used', 'Slightly Used'),
    ]

    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    brand = models.CharField(max_length=100, blank=True, null=True)
    condition = models.CharField(max_length=15, choices=CONDITION_CHOICES, default='new')
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    featured = models.BooleanField(default=False)

    projector_model = models.CharField(max_length=100, blank=True, null=True)  
    printer_model = models.CharField(max_length=100, blank=True, null=True)
    printer_function = models.CharField(max_length=100, blank=True, null=True)  
    scanner_model = models.CharField(max_length=100, blank=True, null=True) 
    scanner_function = models.CharField(max_length=100, blank=True, null=True)  
    accessary_model = models.CharField(max_length=100, blank=True, null=True) 
    accessory_function = models.CharField(max_length=100, blank=True, null=True) 
    desktop_processor = models.CharField(max_length=100, blank=True, null=True)
    desktop_storage = models.CharField(max_length=100, blank=True, null=True)
    desktop_ram = models.CharField(max_length=100, blank=True, null=True)
    desktop_model = models.CharField(max_length=100, blank=True, null=True)
    monitor = models.CharField(max_length=100, blank=True, null=True)
    laptop_processor = models.CharField(max_length=100, blank=True, null=True)
    laptop_storage = models.CharField(max_length=100, blank=True, null=True)
    laptop_ram = models.CharField(max_length=100, blank=True, null=True)
    screen_size = models.CharField(max_length=100, blank=True, null=True)
    

    def __str__(self):
        return f"{self.category} - {self.brand} - {self.model or 'No Model'}"

