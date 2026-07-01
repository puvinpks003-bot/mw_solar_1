from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone

class CustomUserManager(BaseUserManager):
    def create_user(self, mobile_number, password=None, **extra_fields):
        if not mobile_number:
            raise ValueError('The Mobile Number field must be set')
        user = self.model(mobile_number=mobile_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, mobile_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(mobile_number, password, **extra_fields)

class CustomUser(AbstractBaseUser, PermissionsMixin):
    mobile_number = models.CharField(max_length=15, unique=True)
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255)
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    
    # Profile preferences
    dark_mode = models.BooleanField(default=False)
    profile_photo = models.ImageField(upload_to='profile_photos/', null=True, blank=True)

    objects = CustomUserManager()

    USERNAME_FIELD = 'mobile_number'
    REQUIRED_FIELDS = ['email', 'full_name']

    def __str__(self):
        return f"{self.full_name} ({self.mobile_number})"


class SolarCalculation(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='calculations')
    monthly_bill = models.DecimalField(max_digits=12, decimal_places=2)
    investment = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Savings projections
    annual_savings = models.DecimalField(max_digits=12, decimal_places=2)
    three_year = models.DecimalField(max_digits=12, decimal_places=2)
    five_year = models.DecimalField(max_digits=12, decimal_places=2)
    ten_year = models.DecimalField(max_digits=12, decimal_places=2)
    fifteen_year = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    twenty_year = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Metrics
    roi = models.DecimalField(max_digits=5, decimal_places=2, help_text="Return on Investment %")
    break_even = models.DecimalField(max_digits=5, decimal_places=2, help_text="Break even period in years")
    maintenance_cost = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Environmental impact
    carbon_saved = models.DecimalField(max_digits=10, decimal_places=2, help_text="Tons of CO2")
    trees_saved = models.IntegerField()
    
    net_profit = models.DecimalField(max_digits=12, decimal_places=2)
    future_value = models.DecimalField(max_digits=12, decimal_places=2)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Calculation for {self.user.full_name} - {self.created_at.strftime('%Y-%m-%d')}"
    
    class Meta:
        ordering = ['-created_at']
