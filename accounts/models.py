from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings


class CustomUser(AbstractUser):
    """Extended user model with role-based access"""
    ROLE_CHOICES = [
        ('parent', 'Parent/Guardian'),
        ('provider', 'Healthcare Provider'),
        ('admin', 'Administrator'),
    ]
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='parent')
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    
    # Healthcare Provider/Hospital fields
    license_number = models.CharField(max_length=50, blank=True, null=True, help_text="Medical license number")
    license_image = models.ImageField(
        upload_to='licenses/',
        blank=True,
        null=True,
        help_text="Upload medical license certificate (JPG, PNG)"
    )
    facility_name = models.CharField(max_length=200, blank=True, null=True, help_text="Hospital/Clinic name")
    facility_address = models.TextField(blank=True, null=True, help_text="Hospital/Clinic address")
    specialization = models.CharField(max_length=100, blank=True, null=True, help_text="Medical specialization/services")
    
    # Registration number for facility
    registration_number = models.CharField(max_length=100, blank=True, null=True, unique=True, help_text="Hospital registration number")
    
    # Operating hours for healthcare facilities
    opening_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)
    
    # Verification status
    is_verified = models.BooleanField(default=False, help_text="Verified by admin")
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        if self.is_provider() and self.facility_name:
            return f"{self.facility_name} ({self.get_role_display()})"
        return f"{self.username} ({self.get_role_display()})"
    
    def get_full_name(self):
        """Return full name or facility name"""
        if self.is_provider() and self.facility_name:
            return self.facility_name
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    def is_parent(self):
        return self.role == 'parent'
    
    def is_provider(self):
        return self.role == 'provider'
    
    def is_admin_user(self):
        return self.role == 'admin'
    
    def get_provider_display_name(self):
        """Get display name for healthcare provider"""
        if self.is_provider() and self.facility_name:
            return self.facility_name
        return self.get_full_name()


class Child(models.Model):
    """Child profile linked to parent"""
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    
    BLOOD_GROUP_CHOICES = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    ]
    
    parent = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='children',
        limit_choices_to={'role': 'parent'}
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    blood_group = models.CharField(max_length=3, choices=BLOOD_GROUP_CHOICES, blank=True)
    birth_weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Weight in kg")
    
    # Medical information
    allergies = models.TextField(blank=True, help_text="List any known allergies")
    medical_history = models.TextField(blank=True, help_text="Previous medical conditions")
    special_notes = models.TextField(blank=True)
    
    # Profile picture
    profile_picture = models.ImageField(upload_to='children/profiles/', blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Child'
        verbose_name_plural = 'Children'
        ordering = ['-date_of_birth']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def get_age_in_months(self):
        """Calculate age in months for vaccination scheduling"""
        from datetime import date
        today = date.today()
        months = (today.year - self.date_of_birth.year) * 12
        months += today.month - self.date_of_birth.month
        return months
    
    def get_age_display(self):
        """Return human-readable age"""
        months = self.get_age_in_months()
        if months < 12:
            return f"{months} month{'s' if months != 1 else ''}"
        else:
            years = months // 12
            remaining_months = months % 12
            if remaining_months == 0:
                return f"{years} year{'s' if years != 1 else ''}"
            return f"{years} year{'s' if years != 1 else ''}, {remaining_months} month{'s' if remaining_months != 1 else ''}"
