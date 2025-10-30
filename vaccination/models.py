from django.db import models
from django.conf import settings
from datetime import timedelta


class Vaccine(models.Model):
    """Master list of available vaccines"""
    name = models.CharField(max_length=200, unique=True)
    short_name = models.CharField(max_length=50)
    description = models.TextField()
    manufacturer = models.CharField(max_length=200)
    
    # Age recommendations
    recommended_age_days = models.IntegerField(help_text="Age in days when vaccine should be given")
    dose_number = models.IntegerField(default=1, help_text="Which dose in the series")
    total_doses = models.IntegerField(default=1, help_text="Total doses required")
    
    # Spacing between doses
    min_interval_days = models.IntegerField(null=True, blank=True, help_text="Minimum days between doses")
    
    # Additional information
    side_effects = models.TextField(blank=True)
    contraindications = models.TextField(blank=True, help_text="When vaccine should not be given")
    
    is_mandatory = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['recommended_age_days', 'dose_number']
        verbose_name = 'Vaccine'
        verbose_name_plural = 'Vaccines'
    
    def __str__(self):
        return f"{self.name} (Dose {self.dose_number}/{self.total_doses})"
    
    def get_recommended_age_display(self):
        """Convert days to months/years for display"""
        if self.recommended_age_days == 0:
            return "At birth"
        elif self.recommended_age_days < 30:
            return f"{self.recommended_age_days} days"
        elif self.recommended_age_days < 365:
            months = self.recommended_age_days // 30
            return f"{months} month{'s' if months != 1 else ''}"
        else:
            years = self.recommended_age_days // 365
            return f"{years} year{'s' if years != 1 else ''}"


class VaccinationSchedule(models.Model):
    """Auto-generated vaccination schedule for each child"""
    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('due', 'Due'),
        ('overdue', 'Overdue'),
        ('completed', 'Completed'),
        ('missed', 'Missed'),
        ('skipped', 'Skipped'),
    ]
    
    child = models.ForeignKey('accounts.Child', on_delete=models.CASCADE, related_name='schedules')
    vaccine = models.ForeignKey(Vaccine, on_delete=models.CASCADE)
    
    scheduled_date = models.DateField()
    due_date_start = models.DateField(help_text="Start of due date window")
    due_date_end = models.DateField(help_text="End of due date window")
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')
    priority = models.IntegerField(default=0, help_text="Higher number = higher priority")
    
    reminder_sent = models.BooleanField(default=False)
    reminder_sent_date = models.DateTimeField(null=True, blank=True)
    
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['scheduled_date']
        verbose_name = 'Vaccination Schedule'
        verbose_name_plural = 'Vaccination Schedules'
        unique_together = ['child', 'vaccine']
    
    def __str__(self):
        return f"{self.child.first_name} - {self.vaccine.short_name} on {self.scheduled_date}"
    
    def update_status(self):
        """Automatically update status based on dates"""
        from datetime import date
        today = date.today()
        
        if self.status == 'completed':
            return
        
        if today < self.due_date_start:
            self.status = 'upcoming'
        elif self.due_date_start <= today <= self.due_date_end:
            self.status = 'due'
        else:
            self.status = 'overdue'
        
        self.save()


class VaccinationRecord(models.Model):
    """Actual vaccination records when vaccine is administered"""
    schedule = models.OneToOneField(
        VaccinationSchedule, 
        on_delete=models.CASCADE, 
        related_name='record'
    )
    
    administered_date = models.DateField()
    administered_time = models.TimeField(null=True, blank=True)
    
    healthcare_provider = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True,
        limit_choices_to={'role': 'provider'}
    )
    
    facility_name = models.CharField(max_length=200)
    facility_address = models.TextField()
    
    batch_number = models.CharField(max_length=100)
    manufacturer = models.CharField(max_length=200)
    expiry_date = models.DateField()
    
    # Injection details
    route = models.CharField(max_length=50, default='Intramuscular', help_text="Route of administration")
    site = models.CharField(max_length=100, help_text="Body site where injected")
    dose_given = models.CharField(max_length=50)
    
    # Adverse reactions
    adverse_reaction = models.BooleanField(default=False)
    reaction_details = models.TextField(blank=True)
    
    # Next dose information
    next_dose_date = models.DateField(null=True, blank=True)
    
    notes = models.TextField(blank=True)
    certificate_generated = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='vaccination_records_updated'
    )
    
    class Meta:
        ordering = ['-administered_date']
        verbose_name = 'Vaccination Record'
        verbose_name_plural = 'Vaccination Records'
    
    def __str__(self):
        return f"{self.schedule.child.first_name} - {self.schedule.vaccine.short_name} on {self.administered_date}"
    
    def save(self, *args, **kwargs):
        # Update schedule status to completed
        self.schedule.status = 'completed'
        self.schedule.save()
        super().save(*args, **kwargs)


class Appointment(models.Model):
    """Vaccination appointment bookings"""
    APPOINTMENT_STATUS = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('rescheduled', 'Rescheduled'),
    ]
    
    TIME_SLOTS = [
        ('09:00', '09:00 AM - 10:00 AM'),
        ('10:00', '10:00 AM - 11:00 AM'),
        ('11:00', '11:00 AM - 12:00 PM'),
        ('12:00', '12:00 PM - 01:00 PM'),
        ('14:00', '02:00 PM - 03:00 PM'),
        ('15:00', '03:00 PM - 04:00 PM'),
        ('16:00', '04:00 PM - 05:00 PM'),
        ('17:00', '05:00 PM - 06:00 PM'),
    ]
    
    # Appointment details
    child = models.ForeignKey('accounts.Child', on_delete=models.CASCADE, related_name='appointments')
    parent = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='appointments')
    vaccine_schedule = models.ForeignKey(VaccinationSchedule, on_delete=models.CASCADE, related_name='appointments')
    
    # Healthcare provider
    healthcare_provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='provider_appointments',
        limit_choices_to={'role': 'provider'}
    )
    
    # Clinic information
    clinic_name = models.CharField(max_length=200, blank=True)
    clinic_address = models.TextField(blank=True)
    
    # Date and time
    appointment_date = models.DateField()
    appointment_time = models.CharField(max_length=5, choices=TIME_SLOTS)
    
    # Status
    status = models.CharField(max_length=20, choices=APPOINTMENT_STATUS, default='pending')
    
    # Additional information
    symptoms = models.TextField(blank=True, help_text="Any symptoms or concerns")
    notes = models.TextField(blank=True)
    
    # Cancellation details
    cancellation_reason = models.TextField(blank=True)
    cancelled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cancelled_appointments'
    )
    cancelled_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-appointment_date', '-appointment_time']
        verbose_name = 'Appointment'
        verbose_name_plural = 'Appointments'
    
    def __str__(self):
        return f"{self.child.first_name} - {self.vaccine_schedule.vaccine.short_name} on {self.appointment_date}"
    
    def can_cancel(self):
        """Check if appointment can be cancelled (24 hours before)"""
        from datetime import datetime, timedelta
        appointment_datetime = datetime.combine(
            self.appointment_date, 
            datetime.strptime(self.appointment_time, '%H:%M').time()
        )
        return datetime.now() < appointment_datetime - timedelta(hours=24)
    
    def confirm_appointment(self):
        """Confirm the appointment"""
        self.status = 'confirmed'
        self.save()
    
    def complete_appointment(self):
        """Mark appointment as completed"""
        self.status = 'completed'
        self.save()
    
    def get_appointment_time_display(self):
        """Get formatted time display"""
        for value, label in self.TIME_SLOTS:
            if value == self.appointment_time:
                return label
        return self.appointment_time
