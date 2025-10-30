from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Home
    path('', views.home, name='home'),
    
    # Registration - Direct to Parent/Provider (no choice page)
    # path('register/', views.register, name='register'),  # REMOVED
    path('register/parent/', views.register_parent, name='register_parent'),
    path('register/provider/', views.register_provider, name='register_provider'),
    
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard & Profile
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),
    
    # Child Management
    path('children/', views.child_list, name='child_list'),
    path('children/add/', views.child_add, name='child_add'),
    path('children/<int:pk>/', views.child_detail, name='child_detail'),
    path('children/<int:pk>/edit/', views.child_edit, name='child_edit'),
    path('children/<int:pk>/delete/', views.child_delete, name='child_delete'),
]
