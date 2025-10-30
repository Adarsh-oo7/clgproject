from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Child


# Parent Registration Form
class ParentRegistrationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your.email@example.com'
        })
    )
    phone = forms.CharField(
        max_length=15,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+91 XXXXXXXXXX'
        })
    )
    address = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Your residential address'
        }),
        required=False
    )
    
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'phone', 'address', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Choose a username'
            }),
        }
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'parent'
        if commit:
            user.save()
        return user


# Healthcare Provider Registration Form
class ProviderRegistrationForm(UserCreationForm):
    facility_name = forms.CharField(
        max_length=200,
        required=True,
        label="Hospital/Clinic Name",
        help_text="Official name of your medical facility",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., City Medical Center, ABC Pediatric Clinic'
        })
    )
    
    facility_email = forms.EmailField(
        required=True,
        label="Hospital/Clinic Email",
        help_text="Official email address",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'info@hospital.com'
        })
    )
    
    facility_phone = forms.CharField(
        max_length=15,
        required=True,
        label="Hospital/Clinic Phone",
        help_text="Main contact number",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+91 XXXXXXXXXX'
        })
    )
    
    facility_address = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Complete address with city and pincode'
        }),
        required=True,
        label="Hospital/Clinic Address"
    )
    
    registration_number = forms.CharField(
        max_length=100,
        required=True,
        label="Hospital Registration Number",
        help_text="Official medical registration number",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'REG/XXXX/XXXX'
        })
    )
    
    license_number = forms.CharField(
        max_length=50,
        required=True,
        label="Medical License Number",
        help_text="Valid medical license",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'LIC-XXXX-XXXX'
        })
    )
    
    license_image = forms.ImageField(
        required=True,
        label="Medical License Certificate Image",
        help_text="Upload a clear image/scan of your medical license (JPG, PNG - Max 5MB)",
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        })
    )
    
    specialization = forms.CharField(
        max_length=100,
        required=True,
        label="Services Offered",
        help_text="Main medical services (e.g., Pediatrics, General Practice, Multi-specialty)",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Pediatrics, Vaccination Services'
        })
    )
    
    opening_time = forms.TimeField(
        required=False,
        label="Opening Time",
        widget=forms.TimeInput(attrs={
            'class': 'form-control',
            'type': 'time',
            'value': '09:00'
        })
    )
    
    closing_time = forms.TimeField(
        required=False,
        label="Closing Time",
        widget=forms.TimeInput(attrs={
            'class': 'form-control',
            'type': 'time',
            'value': '18:00'
        })
    )
    
    username = forms.CharField(
        max_length=150,
        required=True,
        label="Username (Hospital ID)",
        help_text="Use your hospital/clinic name in lowercase without spaces",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., citymedicalhospital, abcclinic'
        })
    )
    
    class Meta:
        model = CustomUser
        fields = [
            'username', 'facility_name', 'facility_email', 'facility_phone',
            'facility_address', 'registration_number', 'license_number',
            'license_image', 'specialization', 'opening_time', 'closing_time',
            'password1', 'password2'
        ]
    
    def clean_username(self):
        """Validate and clean username"""
        username = self.cleaned_data.get('username')
        username = username.lower().replace(' ', '')
        
        if CustomUser.objects.filter(username=username).exists():
            raise forms.ValidationError("This hospital username already exists. Please choose another.")
        
        if len(username) < 3:
            raise forms.ValidationError("Username must be at least 3 characters long.")
        
        return username
    
    def clean_registration_number(self):
        """Validate registration number uniqueness"""
        registration_number = self.cleaned_data.get('registration_number')
        
        if CustomUser.objects.filter(registration_number=registration_number).exists():
            raise forms.ValidationError("This registration number is already registered.")
        
        return registration_number
    
    def clean_license_image(self):
        """Validate license image"""
        license_image = self.cleaned_data.get('license_image')
        
        if license_image:
            if license_image.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Image file is too large. Please upload an image smaller than 5MB.")
            
            valid_extensions = ['jpg', 'jpeg', 'png', 'gif']
            file_ext = license_image.name.split('.')[-1].lower()
            if file_ext not in valid_extensions:
                raise forms.ValidationError("Please upload a valid image file (JPG, PNG, GIF).")
        
        return license_image
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'provider'
        user.email = self.cleaned_data.get('facility_email')
        user.phone = self.cleaned_data.get('facility_phone')
        user.facility_name = self.cleaned_data.get('facility_name')
        user.facility_address = self.cleaned_data.get('facility_address')
        user.registration_number = self.cleaned_data.get('registration_number')
        user.license_number = self.cleaned_data.get('license_number')
        user.license_image = self.cleaned_data.get('license_image')
        user.specialization = self.cleaned_data.get('specialization')
        user.opening_time = self.cleaned_data.get('opening_time')
        user.closing_time = self.cleaned_data.get('closing_time')
        
        if commit:
            user.save()
        return user


# User Profile Form
class UserProfileForm(forms.ModelForm):
    """Update user profile information"""
    
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'phone', 'address']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'First name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Last name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email address'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+91 XXXXXXXXXX'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Your address'
            }),
        }


# Child Form
class ChildForm(forms.ModelForm):
    """Add or edit child information"""
    
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    class Meta:
        model = Child
        fields = [
            'first_name', 'last_name', 'date_of_birth', 'gender',
            'blood_group', 'birth_weight', 'allergies', 'medical_history',
            'special_notes', 'profile_picture'
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'First name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Last name'
            }),
            'gender': forms.Select(attrs={
                'class': 'form-select'
            }),
            'blood_group': forms.Select(attrs={
                'class': 'form-select'
            }),
            'birth_weight': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.1',
                'placeholder': 'Weight in kg'
            }),
            'allergies': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'List any known allergies'
            }),
            'medical_history': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Previous medical conditions'
            }),
            'special_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Any special notes'
            }),
            'profile_picture': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
        }
