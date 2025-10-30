from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Notification, NotificationPreference
from .forms import NotificationPreferenceForm

@login_required
def notification_list(request):
    """Display all notifications for logged-in user"""
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    
    # Separate by status
    unread = notifications.filter(status__in=['pending', 'sent'])
    read = notifications.filter(status='read')
    
    context = {
        'unread_notifications': unread,
        'read_notifications': read,
        'total_unread': unread.count(),
    }
    return render(request, 'notifications/list.html', context)

@login_required
def mark_as_read(request, pk):
    """Mark notification as read"""
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.mark_as_read()
    messages.success(request, 'Notification marked as read.')
    return redirect('notifications:list')

@login_required
def notification_preferences(request):
    """Manage notification preferences"""
    preference, created = NotificationPreference.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = NotificationPreferenceForm(request.POST, instance=preference)
        if form.is_valid():
            form.save()
            messages.success(request, 'Notification preferences updated successfully!')
            return redirect('notifications:preferences')
    else:
        form = NotificationPreferenceForm(instance=preference)
    
    context = {
        'form': form,
        'preference': preference,
    }
    return render(request, 'notifications/preferences.html', context)

@login_required
def unread_count(request):
    """Return unread notification count as JSON"""
    count = Notification.objects.filter(
        user=request.user,
        status__in=['pending', 'sent']
    ).count()
    return JsonResponse({'count': count})
