from django.contrib import admin
from .models import Vaccine, VaccinationSchedule, VaccinationRecord, Appointment


@admin.register(Vaccine)
class VaccineAdmin(admin.ModelAdmin):
    list_display = ['name', 'short_name', 'dose_number', 'total_doses', 'get_recommended_age_display', 'is_mandatory', 'is_active']
    list_filter = ['is_mandatory', 'is_active', 'total_doses']
    search_fields = ['name', 'short_name', 'manufacturer']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(VaccinationSchedule)
class VaccinationScheduleAdmin(admin.ModelAdmin):
    list_display = ['child', 'vaccine', 'scheduled_date', 'status', 'reminder_sent']
    list_filter = ['status', 'reminder_sent', 'scheduled_date']
    search_fields = ['child__first_name', 'child__last_name', 'vaccine__name']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['mark_as_completed']
    
    def mark_as_completed(self, request, queryset):
        queryset.update(status='completed')
    mark_as_completed.short_description = "Mark selected as completed"


@admin.register(VaccinationRecord)
class VaccinationRecordAdmin(admin.ModelAdmin):
    list_display = ['schedule', 'administered_date', 'healthcare_provider', 'facility_name', 'adverse_reaction']
    list_filter = ['administered_date', 'adverse_reaction', 'certificate_generated']
    search_fields = ['schedule__child__first_name', 'batch_number', 'facility_name']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Schedule Information', {
            'fields': ('schedule', 'administered_date', 'administered_time')
        }),
        ('Provider Details', {
            'fields': ('healthcare_provider', 'facility_name', 'facility_address')
        }),
        ('Vaccine Details', {
            'fields': ('batch_number', 'manufacturer', 'expiry_date', 'route', 'site', 'dose_given')
        }),
        ('Adverse Reactions', {
            'fields': ('adverse_reaction', 'reaction_details')
        }),
        ('Additional Information', {
            'fields': ('next_dose_date', 'notes', 'certificate_generated', 'created_at', 'updated_by')
        }),
    )


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    # REMOVED hospital field - now uses healthcare_provider instead
    list_display = ['child', 'vaccine_schedule', 'healthcare_provider', 'appointment_date', 'appointment_time', 'status']
    list_filter = ['status', 'appointment_date', 'healthcare_provider']
    search_fields = ['child__first_name', 'child__last_name', 'parent__username']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['confirm_appointments', 'cancel_appointments']
    
    fieldsets = (
        ('Appointment Details', {
            'fields': ('child', 'parent', 'vaccine_schedule', 'healthcare_provider')
        }),
        ('Clinic Information', {
            'fields': ('clinic_name', 'clinic_address')
        }),
        ('Date & Time', {
            'fields': ('appointment_date', 'appointment_time')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Medical Information', {
            'fields': ('symptoms', 'notes')
        }),
        ('Cancellation', {
            'fields': ('cancellation_reason', 'cancelled_by', 'cancelled_at'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def confirm_appointments(self, request, queryset):
        queryset.update(status='confirmed')
    confirm_appointments.short_description = "Confirm selected appointments"
    
    def cancel_appointments(self, request, queryset):
        queryset.update(status='cancelled')
    cancel_appointments.short_description = "Cancel selected appointments"
