from django.contrib import admin
from .models import NotificationPreference, Notification, NotificationTemplate

@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = ['user', 'email_enabled', 'sms_enabled', 'inapp_enabled', 'reminder_days_before']
    list_filter = ['email_enabled', 'sms_enabled', 'inapp_enabled']
    search_fields = ['user__username', 'user__email']

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'notification_type', 'category', 'title', 'status', 'scheduled_time', 'sent_time']
    list_filter = ['notification_type', 'category', 'status', 'scheduled_time']
    search_fields = ['user__username', 'title', 'message']
    readonly_fields = ['created_at', 'sent_time', 'read_time']
    actions = ['mark_as_sent', 'mark_as_read']
    
    def mark_as_sent(self, request, queryset):
        for notification in queryset:
            notification.mark_as_sent()
    mark_as_sent.short_description = "Mark selected as sent"
    
    def mark_as_read(self, request, queryset):
        for notification in queryset:
            notification.mark_as_read()
    mark_as_read.short_description = "Mark selected as read"

@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'is_active', 'created_at']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'subject_template', 'body_template']
