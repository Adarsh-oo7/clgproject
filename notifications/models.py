from django.db import models
from django.conf import settings

class NotificationPreference(models.Model):
    """User notification preferences"""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notification_preference'
    )
    
    # Notification channels
    email_enabled = models.BooleanField(default=True)
    sms_enabled = models.BooleanField(default=False)
    inapp_enabled = models.BooleanField(default=True)
    
    # Timing preferences
    reminder_days_before = models.IntegerField(default=7, help_text="Days before due date to send reminder")
    send_on_due_date = models.BooleanField(default=True)
    send_overdue_reminders = models.BooleanField(default=True)
    
    # Additional preferences
    daily_digest = models.BooleanField(default=False, help_text="Receive daily summary of upcoming vaccinations")
    weekly_report = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Notification Preference'
        verbose_name_plural = 'Notification Preferences'
    
    def __str__(self):
        return f"Preferences for {self.user.username}"


class Notification(models.Model):
    """Individual notifications sent to users"""
    NOTIFICATION_TYPE_CHOICES = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('inapp', 'In-App'),
    ]
    
    NOTIFICATION_CATEGORY_CHOICES = [
        ('reminder', 'Vaccination Reminder'),
        ('overdue', 'Overdue Alert'),
        ('completed', 'Vaccination Completed'),
        ('scheduled', 'Vaccination Scheduled'),
        ('rescheduled', 'Vaccination Rescheduled'),
        ('cancelled', 'Vaccination Cancelled'),
        ('general', 'General Notification'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
        ('read', 'Read'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPE_CHOICES)
    category = models.CharField(max_length=20, choices=NOTIFICATION_CATEGORY_CHOICES, default='general')
    
    title = models.CharField(max_length=200)
    message = models.TextField()
    
    # Optional links to related objects
    schedule = models.ForeignKey(
        'vaccination.VaccinationSchedule',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications'
    )
    
    child = models.ForeignKey(
        'accounts.Child',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications'
    )
    
    # Scheduling
    scheduled_time = models.DateTimeField()
    sent_time = models.DateTimeField(null=True, blank=True)
    read_time = models.DateTimeField(null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Delivery details
    delivery_details = models.TextField(blank=True, help_text="Delivery status or error message")
    retry_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['scheduled_time']),
        ]
    
    def __str__(self):
        return f"{self.get_notification_type_display()} to {self.user.username} - {self.title}"
    
    def mark_as_sent(self):
        """Mark notification as sent"""
        from django.utils import timezone
        self.status = 'sent'
        self.sent_time = timezone.now()
        self.save()
    
    def mark_as_read(self):
        """Mark notification as read"""
        from django.utils import timezone
        if self.status == 'sent':
            self.status = 'read'
            self.read_time = timezone.now()
            self.save()
    
    def mark_as_failed(self, error_message=''):
        """Mark notification as failed"""
        self.status = 'failed'
        self.delivery_details = error_message
        self.retry_count += 1
        self.save()


class NotificationTemplate(models.Model):
    """Reusable notification templates"""
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=20, choices=Notification.NOTIFICATION_CATEGORY_CHOICES)
    
    subject_template = models.CharField(max_length=200, help_text="Subject line (use {{variables}})")
    body_template = models.TextField(help_text="Message body (use {{variables}})")
    
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Notification Template'
        verbose_name_plural = 'Notification Templates'
    
    def __str__(self):
        return self.name
    
    def render(self, context):
        """Render template with context data"""
        from django.template import Context, Template
        subject = Template(self.subject_template).render(Context(context))
        body = Template(self.body_template).render(Context(context))
        return subject, body
