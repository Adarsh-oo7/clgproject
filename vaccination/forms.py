from django import forms
from datetime import date
from .models import VaccinationRecord, VaccinationSchedule, Appointment
from accounts.models import CustomUser


class VaccinationRecordForm(forms.ModelForm):
    """Form for adding vaccination records"""
    administered_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )
    administered_time = forms.TimeField(
        widget=forms.TimeInput(attrs={
            'type': 'time',
            'class': 'form-control'
        }),
        required=False
    )
    expiry_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )
    next_dose_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        }),
        required=False
    )
    
    class Meta:
        model = VaccinationRecord
        fields = [
            'administered_date', 'administered_time', 'facility_name', 
            'facility_address', 'batch_number', 'manufacturer', 'expiry_date',
            'route', 'site', 'dose_given', 'adverse_reaction', 
            'reaction_details', 'next_dose_date', 'notes'
        ]
        widgets = {
            'facility_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Facility name'
            }),
            'facility_address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Facility address'
            }),
            'batch_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Batch number'
            }),
            'manufacturer': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Manufacturer'
            }),
            'route': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Intramuscular'
            }),
            'site': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Left arm'
            }),
            'dose_given': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Dose given'
            }),
            'adverse_reaction': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'reaction_details': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Describe any adverse reactions'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes'
            }),
        }


class ScheduleFilterForm(forms.Form):
    """Form for filtering vaccination schedules"""
    STATUS_CHOICES = [
        ('', 'All Statuses'),
        ('upcoming', 'Upcoming'),
        ('due', 'Due'),
        ('overdue', 'Overdue'),
        ('completed', 'Completed'),
        ('missed', 'Missed'),
        ('skipped', 'Skipped'),
    ]
    
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    date_from = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        }),
        required=False,
        label="From Date"
    )
    date_to = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        }),
        required=False,
        label="To Date"
    )


class AppointmentBookingForm(forms.ModelForm):
    """Form for booking vaccination appointments"""
    
    class Meta:
        model = Appointment
        fields = [
            'healthcare_provider',
            'appointment_date',
            'appointment_time',
            'clinic_name',
            'clinic_address',
            'symptoms',
            'notes'
        ]
        widgets = {
            'healthcare_provider': forms.Select(attrs={
                'class': 'form-select',
                'placeholder': 'Select Healthcare Provider'
            }),
            'appointment_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'min': date.today().strftime('%Y-%m-%d')
            }),
            'appointment_time': forms.Select(attrs={
                'class': 'form-select'
            }),
            'clinic_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': "Provider's Clinic Name (Optional)"
            }),
            'clinic_address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Clinic Address (Optional)'
            }),
            'symptoms': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Any symptoms or concerns?'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes'
            }),
        }
        labels = {
            'healthcare_provider': 'Select Healthcare Provider *',
            'clinic_name': 'Clinic/Hospital Name (Optional)',
            'clinic_address': 'Clinic Address (Optional)',
            'appointment_date': 'Appointment Date *',
            'appointment_time': 'Appointment Time *',
            'symptoms': 'Symptoms or Concerns',
            'notes': 'Additional Notes',
        }
    
    def __init__(self, *args, **kwargs):
        child = kwargs.pop('child', None)
        super().__init__(*args, **kwargs)
        
        # Filter only verified and active healthcare providers
        self.fields['healthcare_provider'].queryset = CustomUser.objects.filter(
            role='provider',
            is_active=True,
            is_verified=True  # Only show verified providers
        ).select_related()
        
        # Add help text
        self.fields['healthcare_provider'].help_text = "Select a verified healthcare provider"
        
        # Make clinic fields optional
        self.fields['clinic_name'].required = False
        self.fields['clinic_address'].required = False
    
    def clean_appointment_date(self):
        """Validate appointment date is not in the past"""
        appointment_date = self.cleaned_data.get('appointment_date')
        
        if appointment_date and appointment_date < date.today():
            raise forms.ValidationError("Appointment date cannot be in the past.")
        
        return appointment_date
    
    def clean(self):
        """Validate the entire form"""
        cleaned_data = super().clean()
        healthcare_provider = cleaned_data.get('healthcare_provider')
        appointment_date = cleaned_data.get('appointment_date')
        
        # Check if provider has capacity on that date
        if healthcare_provider and appointment_date:
            from .models import Appointment as AppointmentModel
            # You can add custom validation here if needed
            pass
        
        return cleaned_data
