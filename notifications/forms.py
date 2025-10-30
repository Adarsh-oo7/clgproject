from django import forms
from .models import NotificationPreference

class NotificationPreferenceForm(forms.ModelForm):
    class Meta:
        model = NotificationPreference
        fields = [
            'email_enabled', 'sms_enabled', 'inapp_enabled',
            'reminder_days_before', 'send_on_due_date', 
            'send_overdue_reminders', 'daily_digest', 'weekly_report'
        ]
        widgets = {
            'reminder_days_before': forms.NumberInput(attrs={'min': 1, 'max': 30}),
        }
