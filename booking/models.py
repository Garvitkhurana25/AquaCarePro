# In booking/models.py
from django.db import models
from django.contrib.auth.models import User
import random
from django.core.validators import MinValueValidator, MaxValueValidator

class Service(models.Model):
    slug = models.SlugField(unique=True, null=True, blank=True)
    name = models.CharField(max_length=100)
    description = models.TextField()
    price_info = models.CharField(max_length=100, default='On MRP')
    is_bookable = models.BooleanField(default=True)

    def __str__(self):
        return self.name


STATUS_CHOICES = [
    ('PENDING', 'Pending'),
    ('CONFIRMED', 'Confirmed'),
    ('COMPLETED', 'Completed'),
    ('CANCELLED', 'Cancelled'),
]

class Booking(models.Model):
    class VehicleTypes(models.TextChoices):
        TWO_WHEELER = '2_WHEELER', '2-Wheeler'
        THREE_WHEELER = '3_WHEELER', '3-Wheeler'
        FOUR_WHEELER = '4_WHEELER', '4-Wheeler (Car/SUV)'
        HEAVY = 'HEAVY', 'Heavy Vehicle (Bus/Truck)'

    class AddonChoices(models.TextChoices):
        BRAKE_OIL = 'BRAKE_OIL', 'Brake-Oil Top-up + Air Filter Cleaning'
        COOLANT = 'COOLANT', 'Coolant Top-up + Air Filter Cleaning'

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    services = models.ManyToManyField(Service)
    vehicle_type = models.CharField(max_length=20, choices=VehicleTypes.choices)
    include_interior_wash = models.BooleanField(default=False)
    addon_choice = models.CharField(max_length=20, choices=AddonChoices.choices, null=True, blank=True)
    slot_datetime = models.DateTimeField()
    

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Booking for {self.user.username} on {self.slot_datetime.strftime('%Y-%m-%d %H:%M')}"
        
class Feedback(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback for booking {self.booking.id} - Rating: {self.rating}"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    address = models.CharField(max_length=255, blank=True)
    phone_number = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return self.user.username