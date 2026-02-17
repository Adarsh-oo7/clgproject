from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.utils import timezone
from datetime import date
from accounts.models import Child
from .models import VaccinationSchedule, VaccinationRecord, Vaccine, Appointment
from .forms import VaccinationRecordForm, ScheduleFilterForm, AppointmentBookingForm


@login_required
def vaccination_schedule(request, child_id):
    """Display vaccination schedule for a child"""
    child = get_object_or_404(Child, pk=child_id, parent=request.user)
    schedules = VaccinationSchedule.objects.filter(child=child).select_related('vaccine').order_by('scheduled_date')
    
    # Update statuses
    for schedule in schedules:
        schedule.update_status()
    
    # Get filtered schedules by status
    upcoming_schedules = schedules.filter(status='upcoming')
    due_schedules = schedules.filter(status='due')
    overdue_schedules = schedules.filter(status='overdue')
    completed_schedules = schedules.filter(status='completed')
    
    # ✅ NEW: Rescheduled appointments for this child
    rescheduled_appointments = Appointment.objects.filter(
        child=child,
        status='rescheduled'
    ).select_related('vaccine_schedule__vaccine', 'healthcare_provider').order_by('-appointment_date')[:5]
    
    context = {
        'child': child,
        'schedules': schedules,
        'upcoming_schedules': upcoming_schedules,
        'due_schedules': due_schedules,
        'overdue_schedules': overdue_schedules,
        'completed_schedules': completed_schedules,
        'rescheduled_appointments': rescheduled_appointments,  # ✅ Added
    }
    return render(request, 'vaccination/schedule.html', context)


@login_required
def add_record(request, schedule_id):
    """Add vaccination record (Healthcare provider only)"""
    if not request.user.is_provider():
        messages.error(request, 'Only healthcare providers can add vaccination records.')
        return redirect('accounts:dashboard')
    
    schedule = get_object_or_404(VaccinationSchedule, pk=schedule_id)
    
    if request.method == 'POST':
        form = VaccinationRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.schedule = schedule
            record.healthcare_provider = request.user
            record.updated_by = request.user
            record.save()
            schedule.status = 'completed'
            schedule.save()
            messages.success(request, 'Vaccination record added successfully!')
            return redirect('vaccination:record_detail', pk=record.pk)
    else:
        form = VaccinationRecordForm()
    
    context = {
        'form': form,
        'schedule': schedule,
    }
    return render(request, 'vaccination/record_form.html', context)


@login_required
def record_detail(request, pk):
    """View vaccination record details"""
    record = get_object_or_404(VaccinationRecord, pk=pk)
    
    # Check permissions
    if not (request.user == record.schedule.child.parent or 
            request.user.is_provider() or 
            request.user.is_admin_user()):
        messages.error(request, 'You do not have permission to view this record.')
        return redirect('accounts:dashboard')
    
    return render(request, 'vaccination/record_detail.html', {'record': record})


@login_required
def vaccination_history(request, child_id):
    """Display vaccination history for a child"""
    child = get_object_or_404(Child, pk=child_id)
    
    # Check permissions
    if not (request.user == child.parent or 
            request.user.is_provider() or 
            request.user.is_admin_user()):
        messages.error(request, 'You do not have permission to view this history.')
        return redirect('accounts:dashboard')
    
    records = VaccinationRecord.objects.filter(
        schedule__child=child
    ).select_related('schedule__vaccine', 'healthcare_provider').order_by('-administered_date')
    
    context = {
        'child': child,
        'records': records,
    }
    return render(request, 'vaccination/history.html', context)


@login_required
def generate_certificate(request, record_id):
    """Generate vaccination certificate PDF"""
    record = get_object_or_404(VaccinationRecord, pk=record_id)
    
    # Check permissions
    if not (request.user == record.schedule.child.parent or 
            request.user.is_provider() or 
            request.user.is_admin_user()):
        messages.error(request, 'You do not have permission to generate this certificate.')
        return redirect('accounts:dashboard')
    
    # For now, return a simple HTML page
    return render(request, 'vaccination/certificate.html', {'record': record})


@login_required
def analytics_dashboard(request):
    """Analytics dashboard (Admin and Providers only)"""
    if not (request.user.is_provider() or request.user.is_admin_user()):
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    # Get statistics
    total_children = Child.objects.count()
    total_vaccines = Vaccine.objects.filter(is_active=True).count()
    total_schedules = VaccinationSchedule.objects.count()
    completed_vaccinations = VaccinationSchedule.objects.filter(status='completed').count()
    
    context = {
        'total_children': total_children,
        'total_vaccines': total_vaccines,
        'total_schedules': total_schedules,
        'completed_vaccinations': completed_vaccinations,
    }
    return render(request, 'vaccination/analytics.html', context)


@login_required
def reports(request):
    """Generate reports (Admin and Providers only)"""
    if not (request.user.is_provider() or request.user.is_admin_user()):
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    return render(request, 'vaccination/reports.html')


@login_required
def book_appointment(request, schedule_id):
    """Book vaccination appointment with healthcare provider - WITH LOCATION SEARCH"""
    schedule = get_object_or_404(VaccinationSchedule, pk=schedule_id)
    
    if request.user != schedule.child.parent:
        messages.error(request, 'You can only book appointments for your own children.')
        return redirect('accounts:dashboard')
    
    # 🆕 NEW: Get location from GET or POST
    location_search = request.GET.get('location', '').strip() or request.POST.get('location_search', '').strip()
    
    if request.method == 'POST':
        form = AppointmentBookingForm(request.POST, child=schedule.child, location=location_search)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.child = schedule.child
            appointment.parent = request.user
            appointment.vaccine_schedule = schedule
            appointment.status = 'pending'
            appointment.save()
            
            messages.success(request, 'Appointment booked successfully!')
            return redirect('vaccination:appointment_detail', pk=appointment.pk)
    else:
        form = AppointmentBookingForm(child=schedule.child, location=location_search)
    
    context = {
        'form': form,
        'schedule': schedule,
        'child': schedule.child,
        'location_search': location_search,  # 🆕 NEW
    }
    return render(request, 'vaccination/book_appointment.html', context)


@login_required
def appointment_detail(request, pk):
    """View appointment details"""
    appointment = get_object_or_404(Appointment, pk=pk)
    
    # Check permissions
    if not (request.user == appointment.parent or 
            request.user == appointment.healthcare_provider or 
            request.user.is_admin_user()):
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    context = {'appointment': appointment}
    return render(request, 'vaccination/appointment_detail.html', context)


@login_required
def appointment_list(request):
    """List user's appointments"""
    if request.user.is_parent():
        appointments = Appointment.objects.filter(parent=request.user).select_related(
            'child', 'vaccine_schedule__vaccine', 'healthcare_provider'
        ).order_by('-appointment_date')
    elif request.user.is_provider():
        appointments = Appointment.objects.filter(healthcare_provider=request.user).select_related(
            'child', 'vaccine_schedule__vaccine', 'parent'
        ).order_by('-appointment_date')
    else:
        appointments = Appointment.objects.select_related(
            'child', 'vaccine_schedule__vaccine', 'healthcare_provider', 'parent'
        ).order_by('-appointment_date')
    
    context = {
        'appointments': appointments,
        'is_parent': request.user.is_parent(),
        'is_provider': request.user.is_provider(),
    }
    return render(request, 'vaccination/appointment_list.html', context)


@login_required
def confirm_appointment(request, pk):
    """Healthcare provider confirms appointment"""
    if not request.user.is_provider():
        messages.error(request, 'Only healthcare providers can confirm appointments.')
        return redirect('accounts:dashboard')
    
    appointment = get_object_or_404(Appointment, pk=pk, healthcare_provider=request.user)
    
    if request.method == 'POST':
        appointment.status = 'confirmed'
        appointment.confirmed_at = timezone.now()
        appointment.save()
        messages.success(request, f'Appointment confirmed for {appointment.child.get_full_name()}')
        return redirect('vaccination:appointment_detail', pk=pk)
    
    return render(request, 'vaccination/confirm_appointment.html', {'appointment': appointment})


@login_required
def complete_appointment(request, pk):
    """Mark appointment as completed and create vaccination record"""
    if not request.user.is_provider():
        messages.error(request, 'Only healthcare providers can complete appointments.')
        return redirect('accounts:dashboard')
    
    appointment = get_object_or_404(Appointment, pk=pk, healthcare_provider=request.user)
    
    if request.method == 'POST':
        form = VaccinationRecordForm(request.POST)
        if form.is_valid():
            # Create vaccination record
            record = form.save(commit=False)
            record.schedule = appointment.vaccine_schedule
            record.healthcare_provider = request.user
            record.updated_by = request.user
            record.save()
            
            # Mark appointment as completed and schedule as completed
            appointment.status = 'completed'
            appointment.completed_at = timezone.now()
            appointment.save()
            appointment.vaccine_schedule.status = 'completed'
            appointment.vaccine_schedule.save()
            
            messages.success(request, 'Appointment completed and vaccination record created!')
            return redirect('vaccination:record_detail', pk=record.pk)
    else:
        form = VaccinationRecordForm()
    
    return render(request, 'vaccination/complete_appointment.html', {
        'form': form,
        'appointment': appointment
    })


@login_required
def reschedule_appointment(request, pk):
    """Reschedule appointment (Parent or Provider)"""
    appointment = get_object_or_404(Appointment, pk=pk)
    
    # Check permissions
    if not (request.user == appointment.parent or request.user == appointment.healthcare_provider):
        messages.error(request, 'You cannot reschedule this appointment.')
        return redirect('accounts:dashboard')
    
    if appointment.status == 'cancelled':
        messages.error(request, 'Cannot reschedule a cancelled appointment.')
        return redirect('vaccination:appointment_detail', pk=pk)
    
    if request.method == 'POST':
        new_date = request.POST.get('new_date')
        new_time = request.POST.get('new_time')
        reason = request.POST.get('reason', '')
        
        if new_date and new_time:
            # Store original date if not already stored
            if not hasattr(appointment, 'original_date') or appointment.original_date is None:
                appointment.original_date = appointment.appointment_date
            
            appointment.appointment_date = new_date
            appointment.appointment_time = new_time
            appointment.status = 'rescheduled'
            appointment.reschedule_reason = reason
            appointment.save()
            
            messages.success(request, 'Appointment rescheduled successfully!')
            return redirect('vaccination:appointment_detail', pk=pk)
        else:
            messages.error(request, 'Please select both date and time.')
    
    return render(request, 'vaccination/reschedule_appointment.html', {'appointment': appointment})


@login_required
def cancel_appointment(request, pk):
    """Cancel appointment - Works for both parent and provider"""
    appointment = get_object_or_404(Appointment, pk=pk)
    
    # Check if user is parent or provider of this appointment
    if request.user != appointment.parent and request.user != appointment.healthcare_provider:
        messages.error(request, 'You cannot cancel this appointment.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        reason = request.POST.get('reason', '')
        
        if not appointment.can_cancel():
            messages.error(request, 'Cannot cancel appointment less than 24 hours before scheduled time.')
            return redirect('vaccination:appointment_detail', pk=pk)
        
        appointment.status = 'cancelled'
        appointment.cancelled_by = request.user
        appointment.cancelled_at = timezone.now()
        appointment.cancellation_reason = reason
        appointment.save()
        
        messages.success(request, 'Appointment cancelled successfully.')
        return redirect('vaccination:appointment_list')
    
    return render(request, 'vaccination/cancel_appointment.html', {'appointment': appointment})

@login_required
def generate_certificate(request, schedule_id=None, record_id=None):
    """Generate vaccination certificate PDF"""
    if record_id:
        record = get_object_or_404(VaccinationRecord, pk=record_id)
        schedule = record.schedule
    elif schedule_id:
        schedule = get_object_or_404(VaccinationSchedule, pk=schedule_id)
        # Try to get related record
        record = VaccinationRecord.objects.filter(schedule=schedule).first()
    else:
        messages.error(request, 'Invalid certificate request.')
        return redirect('accounts:dashboard')
    
    # Check permissions
    if not (request.user == schedule.child.parent or 
            request.user.is_provider() or 
            request.user.is_admin_user()):
        messages.error(request, 'You do not have permission to generate this certificate.')
        return redirect('accounts:dashboard')
    
    context = {
        'schedule': schedule,
        'record': record,
        'child': schedule.child,
    }
    return render(request, 'vaccination/certificate.html', context)
