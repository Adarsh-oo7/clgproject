from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Child


class CustomUserAdmin(UserAdmin):
    """Custom user admin"""
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Additional Info', {
            'fields': (
                'role', 'phone', 'address', 'license_number', 
                'facility_name', 'facility_address', 'specialization',
                'registration_number', 'license_image', 'opening_time', 
                'closing_time', 'is_verified'
            )
        }),
    )
    
    list_display = ('username', 'email', 'get_role_display', 'is_verified', 'is_staff')
    list_filter = ('role', 'is_verified', 'is_staff', 'is_active')
    search_fields = ('username', 'email', 'facility_name')


class ChildAdmin(admin.ModelAdmin):
    """Child admin"""
    list_display = ('get_full_name', 'parent', 'date_of_birth', 'gender', 'created_at')
    list_filter = ('gender', 'created_at')
    search_fields = ('first_name', 'last_name', 'parent__username')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('parent', 'first_name', 'last_name', 'date_of_birth', 'gender')
        }),
        ('Medical Information', {
            'fields': ('blood_group', 'birth_weight', 'allergies', 'medical_history', 'special_notes')
        }),
        ('Profile Picture', {
            'fields': ('profile_picture',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Child, ChildAdmin)
