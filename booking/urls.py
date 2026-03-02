# aquacare_pro/booking/urls.py

from django.urls import path
from . import views

urlpatterns = [
    # Kept URLs
    path('', views.landing_page, name='landing_page'),
    path('dashboard/', views.home, name='home'),
    path('facilities/', views.facilities, name='facilities'),
    path('register/', views.register, name='register'),
    path('book/', views.booking_view, name='booking_view'),
    path('profile/', views.profile_view, name='profile'),
    path('feedback/<int:booking_id>/', views.feedback_view, name='feedback_view'),
    path('management/login/', views.admin_login_view, name='admin_login'),
    path('management/dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('management/feedback/', views.manage_feedback_view, name='manage_feedback'),
    path('redirect-after-login/', views.redirect_after_login, name='redirect_after_login'),
    path('management/users/', views.manage_users_view, name='manage_users'),
    path('management/users/<int:user_id>/edit/', views.edit_user_view, name='edit_user'),
    path('management/users/<int:user_id>/delete/', views.delete_user_view, name='delete_user'),
    path('management/bookings/', views.manage_bookings_view, name='manage_bookings'),
    path('management/bookings/<int:booking_id>/edit/', views.edit_booking_view, name='edit_booking'),
    path('management/bookings/<int:booking_id>/delete/', views.delete_booking_view, name='delete_booking'),
    path('management/services/', views.manage_services_view, name='manage_services'),
    path('management/services/add/', views.add_edit_service_view, name='add_service'),
    path('management/services/<int:service_id>/edit/', views.add_edit_service_view, name='edit_service'),
    path('management/services/<int:service_id>/delete/', views.delete_service_view, name='delete_service'),

]