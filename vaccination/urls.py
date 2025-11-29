from django.urls import path
from . import views

app_name = 'vaccination'

urlpatterns = [
    # Vaccination Schedule & Records
    path('schedule/<int:child_id>/', views.vaccination_schedule, name='schedule'),
    path('record/add/<int:schedule_id>/', views.add_record, name='add_record'),
    path('record/<int:pk>/', views.record_detail, name='record_detail'),
    path('records/<int:child_id>/', views.vaccination_history, name='history'),
    path('certificate/<int:record_id>/', views.generate_certificate, name='certificate'),
    
    # Analytics and Reports
    path('analytics/', views.analytics_dashboard, name='analytics'),
    path('reports/', views.reports, name='reports'),
    
    # Appointments - Booking & Viewing
    path('appointment/book/<int:schedule_id>/', views.book_appointment, name='book_appointment'),
    path('appointment/<int:pk>/', views.appointment_detail, name='appointment_detail'),
    path('appointments/', views.appointment_list, name='appointment_list'),
    
    # Appointment Status Management (Healthcare Provider)
    path('appointment/<int:pk>/confirm/', views.confirm_appointment, name='confirm_appointment'),
    path('appointment/<int:pk>/complete/', views.complete_appointment, name='complete_appointment'),
    path('appointment/<int:pk>/reschedule/', views.reschedule_appointment, name='reschedule_appointment'),
    path('appointment/<int:pk>/cancel/', views.cancel_appointment, name='cancel_appointment'),
    path('certificate/<int:schedule_id>/', views.generate_certificate, name='generate_certificate'),
    path('certificate/record/<int:record_id>/', views.generate_certificate, name='certificate_record'),
]
