from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from datetime import date
from .models import Child, CustomUser
from .forms import ParentRegistrationForm, ProviderRegistrationForm, ChildForm, UserProfileForm


def home(request):
    """Homepage"""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    return render(request, 'accounts/home.html')


def register_parent(request):
    """Parent registration"""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = ParentRegistrationForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                login(request, user)
                messages.success(request, f'Welcome to VacciCare, {user.get_full_name() or user.username}!')
                return redirect('accounts:dashboard')
            except IntegrityError:
                messages.error(request, 'Username already exists. Please choose a different username.')
                form.add_error('username', 'This username is already taken.')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ParentRegistrationForm()
    
    return render(request, 'accounts/register_parent.html', {'form': form})


def register_provider(request):
    """Healthcare Provider registration"""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = ProviderRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                user = form.save()
                login(request, user)
                messages.success(
                    request, 
                    f'Welcome {user.facility_name}! Your facility has been registered. '
                    'Admin will verify your credentials soon.'
                )
                return redirect('accounts:dashboard')
            except IntegrityError as e:
                if 'registration_number' in str(e):
                    messages.error(request, 'This registration number is already registered.')
                    form.add_error('registration_number', 'Registration number already exists.')
                else:
                    messages.error(request, 'Username already exists. Please choose a different username.')
                    form.add_error('username', 'This username is already taken.')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProviderRegistrationForm()
    
    return render(request, 'accounts/register_provider.html', {'form': form})


def login_view(request):
    """User login"""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            
            # Redirect based on user role
            if user.is_provider():
                return redirect('accounts:dashboard')
            elif user.is_admin_user():
                return redirect('admin:index')
            else:
                return redirect('accounts:dashboard')
        else:
            messages.error(request, 'Invalid username or password. Please try again.')
    
    return render(request, 'accounts/login.html')


def logout_view(request):
    """User logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully. See you soon!')
    return redirect('accounts:home')


@login_required
def dashboard(request):
    """User dashboard based on role with statistics"""
    
    if request.user.is_parent():
        # Parent Dashboard
        children = Child.objects.filter(parent=request.user)
        
        # Get vaccination statistics
        from vaccination.models import VaccinationSchedule
        upcoming = VaccinationSchedule.objects.filter(
            child__in=children, 
            status='upcoming'
        ).count()
        due = VaccinationSchedule.objects.filter(
            child__in=children, 
            status='due'
        ).count()
        overdue = VaccinationSchedule.objects.filter(
            child__in=children, 
            status='overdue'
        ).count()
        completed = VaccinationSchedule.objects.filter(
            child__in=children, 
            status='completed'
        ).count()
        
        context = {
            'children': children,
            'total_children': children.count(),
            'upcoming_count': upcoming,
            'due_count': due,
            'overdue_count': overdue,
            'completed_count': completed,
        }
        return render(request, 'accounts/parent_dashboard.html', context)
    
    elif request.user.is_provider():
        # Healthcare Provider Dashboard
        from vaccination.models import Appointment, VaccinationRecord
        
        today_appointments = Appointment.objects.filter(
            healthcare_provider=request.user,
            appointment_date=date.today()
        ).count()
        
        pending_appointments = Appointment.objects.filter(
            healthcare_provider=request.user,
            status='pending'
        ).count()
        
        completed_today = Appointment.objects.filter(
            healthcare_provider=request.user,
            appointment_date=date.today(),
            status='completed'
        ).count()
        
        # Get recent records
        recent_records = VaccinationRecord.objects.filter(
            healthcare_provider=request.user
        ).select_related('schedule__vaccine').order_by('-administered_date')[:5]
        
        context = {
            'facility_name': request.user.facility_name,
            'is_verified': request.user.is_verified,
            'today_appointments': today_appointments,
            'pending_appointments': pending_appointments,
            'completed_today': completed_today,
            'recent_records': recent_records,
        }
        return render(request, 'accounts/provider_dashboard.html', context)
    
    else:
        # Admin Dashboard
        from vaccination.models import Vaccine
        
        total_children = Child.objects.count()
        total_vaccines = Vaccine.objects.filter(is_active=True).count()
        total_providers = CustomUser.objects.filter(role='provider').count()
        total_parents = CustomUser.objects.filter(role='parent').count()
        unverified_providers = CustomUser.objects.filter(role='provider', is_verified=False).count()
        
        context = {
            'total_children': total_children,
            'total_vaccines': total_vaccines,
            'total_providers': total_providers,
            'total_parents': total_parents,
            'unverified_providers': unverified_providers,
        }
        return render(request, 'accounts/admin_dashboard.html', context)


@login_required
def profile(request):
    """User profile management"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def child_list(request):
    """List all children for logged-in parent"""
    if not request.user.is_parent():
        messages.error(request, 'Access denied. Only parents can view this page.')
        return redirect('accounts:dashboard')
    
    children = Child.objects.filter(parent=request.user).order_by('-created_at')
    return render(request, 'accounts/child_list.html', {'children': children})


@login_required
def child_add(request):
    """Add new child"""
    if not request.user.is_parent():
        messages.error(request, 'Access denied. Only parents can add children.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = ChildForm(request.POST, request.FILES)
        if form.is_valid():
            child = form.save(commit=False)
            child.parent = request.user
            child.save()
            messages.success(request, f'{child.first_name} has been added successfully!')
            
            # Auto-generate vaccination schedule
            try:
                from vaccination.utils import generate_vaccination_schedule
                schedules_created = generate_vaccination_schedule(child)
                
                if schedules_created > 0:
                    messages.info(request, f'{schedules_created} vaccination schedules created automatically.')
                else:
                    messages.warning(request, 'No vaccines found. Please contact administrator to add vaccines.')
            except Exception as e:
                messages.warning(request, f'Child added but could not generate schedule: {str(e)}')
            
            return redirect('accounts:child_detail', pk=child.pk)
    else:
        form = ChildForm()
    
    return render(request, 'accounts/child_form.html', {'form': form, 'action': 'Add'})


@login_required
def child_edit(request, pk):
    """Edit child details"""
    child = get_object_or_404(Child, pk=pk, parent=request.user)
    
    if request.method == 'POST':
        form = ChildForm(request.POST, request.FILES, instance=child)
        if form.is_valid():
            form.save()
            messages.success(request, f'{child.first_name}\'s information has been updated!')
            return redirect('accounts:child_detail', pk=child.pk)
    else:
        form = ChildForm(instance=child)
    
    return render(request, 'accounts/child_form.html', {
        'form': form, 
        'action': 'Edit', 
        'child': child
    })


@login_required
def child_delete(request, pk):
    """Delete child"""
    child = get_object_or_404(Child, pk=pk, parent=request.user)
    
    if request.method == 'POST':
        child_name = child.first_name
        child.delete()
        messages.success(request, f'{child_name}\'s profile has been deleted.')
        return redirect('accounts:child_list')
    
    return render(request, 'accounts/child_confirm_delete.html', {'child': child})


@login_required
def child_detail(request, pk):
    """View child details with upcoming vaccinations"""
    child = get_object_or_404(Child, pk=pk, parent=request.user)
    
    from vaccination.models import VaccinationSchedule, VaccinationRecord, Appointment

    upcoming_schedules = VaccinationSchedule.objects.filter(
        child=child,
        status__in=['upcoming', 'due', 'overdue']
    ).select_related('vaccine').order_by('scheduled_date')[:5]

    recent_records = VaccinationRecord.objects.filter(
        schedule__child=child
    ).select_related('schedule__vaccine').order_by('-administered_date')[:3]

    # Rescheduled appointments for this child
    rescheduled_appointments = Appointment.objects.filter(
        child=child,
        status='rescheduled'
    ).select_related('vaccine_schedule__vaccine', 'healthcare_provider').order_by('-appointment_date')[:5]

    context = {
        'child': child,
        'upcoming_schedules': upcoming_schedules,
        'recent_records': recent_records,
        'rescheduled_appointments': rescheduled_appointments,
    }
    return render(request, 'accounts/child_detail.html', context)
