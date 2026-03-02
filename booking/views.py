# In booking/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Q
from django.contrib import messages
from django.db import IntegrityError
from django.utils import timezone
import datetime
from .forms import ServiceForm

from .models import Service, Booking, Feedback, UserProfile, STATUS_CHOICES
from .forms import SignUpForm, BookingForm, FeedbackForm, UserProfileForm


def landing_page(request):
    if request.user.is_authenticated:
        return redirect('home')
    return render(request, 'booking/landing.html')

def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful! Welcome.")
            return redirect('home')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = SignUpForm()
    return render(request, 'registration/register.html', {'form': form})


def facilities(request):
    services = Service.objects.all().order_by('-is_bookable', 'name')
    vehicle_types = Booking.VehicleTypes.choices
    return render(request, 'booking/facilities.html', {
        'services': services,
        'vehicle_types': vehicle_types
    })

@login_required
def home(request):

    now = timezone.localtime(timezone.now())

    upcoming_bookings = Booking.objects.filter(
        user=request.user, 
        slot_datetime__gte=now,
        status__in=['PENDING', 'CONFIRMED']
    ).order_by('slot_datetime')
    
    past_bookings = Booking.objects.filter(
        user=request.user,
        status='COMPLETED',
        feedback__isnull=True
    ).order_by('-slot_datetime')

    if request.user.is_staff or request.user.is_superuser:
        upcoming_bookings = Booking.objects.filter(
            slot_datetime__gte=now,
            status__in=['PENDING', 'CONFIRMED']
        ).order_by('slot_datetime')
        
        past_bookings = Booking.objects.filter(
            Q(slot_datetime__lt=now) | Q(status='COMPLETED')
        ).order_by('-slot_datetime')

    context = {
        'upcoming_bookings': upcoming_bookings,
        'past_bookings': past_bookings,
        'is_staff_view': request.user.is_staff
    }
    return render(request, 'booking/home.html', context)

 
# Simplified booking_view
@login_required
def booking_view(request):

    preselected_service_id = request.GET.get('service_id')
    preselected_vehicle_type = request.GET.get('vehicle_type')

    initial_data = {}
    if preselected_service_id:
        
        initial_data['services'] = [preselected_service_id]
    if preselected_vehicle_type:
        initial_data['vehicle_type'] = preselected_vehicle_type

    
    booking_date_str = request.POST.get('slot_date', timezone.now().strftime('%Y-%m-%d'))
    booking_date = datetime.datetime.strptime(booking_date_str, '%Y-%m-%d').date()

    booked_slots = Booking.objects.filter(slot_datetime__date=booking_date).values_list('slot_datetime__time', flat=True)
    available_slots = []
    for hour in range(8, 20):
        time = datetime.time(hour, 0)
        slot_datetime = datetime.datetime.combine(booking_date, time)
        is_past = timezone.now() > timezone.make_aware(slot_datetime) if booking_date == timezone.now().date() else False
        if time not in booked_slots and not is_past:
            available_slots.append((time.strftime('%H:%M:%S'), time.strftime('%I:%M %p')))
    
    
    if request.method == 'POST':
        form = BookingForm(request.POST, time_slots=available_slots)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            
            slot_date = form.cleaned_data['slot_date']
            slot_time_str = form.cleaned_data['slot_time']
            slot_time = datetime.datetime.strptime(slot_time_str, '%H:%M:%S').time()
            naive_datetime = datetime.datetime.combine(slot_date, slot_time)
            booking.slot_datetime = timezone.make_aware(naive_datetime)

            booking.save()
            
            form.save_m2m()
            
            messages.success(request, "Your booking has been confirmed!")
            return redirect('home')
    else:
        form = BookingForm(initial=initial_data, time_slots=available_slots)


    all_services = Service.objects.all()
    services_data = {str(service.id): service.slug for service in all_services}
    
    context = {
        'form': form,
        'vehicle_wash_slug': 'vehicle-washing',
        'services_data': services_data,
    }


    return render(request, 'booking/booking_form.html', context)


@login_required
def feedback_view(request, booking_id):
    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user=request.user,
        status='COMPLETED'
    )
    if hasattr(booking, 'feedback'):
        messages.info(request, "You have already submitted feedback for this booking.")
        return redirect('home')
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.booking = booking
            feedback.save()
            messages.success(request, "Thank you for your feedback!")
            return redirect('home')
    else:
        form = FeedbackForm()
    context = {
        'form': form,
        'booking': booking
    }
    return render(request, 'booking/feedback_form.html', context)

@login_required
def profile_view(request):
    # Get or create the UserProfile for the logged-in user
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            # Save the profile fields
            form.save()
            # Save the email field to the User model
            request.user.email = form.cleaned_data['email']
            request.user.save()
            
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('profile')
    else:
        # Pre-populate the form with existing data
        form = UserProfileForm(instance=profile, initial={'email': request.user.email})

    context = {
        'form': form
    }
    return render(request, 'booking/profile.html', context)

def admin_login_view(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None and user.is_staff:
                login(request, user)
                return redirect('admin_dashboard')
            else:
                # This message is shown to non-staff users
                messages.error(request, "Invalid credentials or you are not a staff member.")
    else:
        form = AuthenticationForm()
    
    return render(request, 'booking/admin_login.html', {'form': form})


@login_required
def admin_dashboard_view(request):
    if not request.user.is_staff:
        return redirect('home')

    latest_bookings = Booking.objects.order_by('-created_at')[:10]
    all_users = User.objects.all()
    

    all_feedback = Feedback.objects.order_by('-submitted_at')

    context = {
        'latest_bookings': latest_bookings,
        'user_count': all_users.count(),
        'all_feedback': all_feedback, 
    }
    return render(request, 'booking/admin_dashboard.html', context)


@login_required
def manage_feedback_view(request):
    # Ensure only staff can access this page
    if not request.user.is_staff:
        return redirect('home')


    if request.method == 'POST':
        feedback_id_to_delete = request.POST.get('feedback_id')
        feedback = get_object_or_404(Feedback, id=feedback_id_to_delete)
        feedback.delete()
        messages.success(request, 'Feedback entry has been deleted.')
        return redirect('manage_feedback')


    all_feedback = Feedback.objects.all().order_by('-submitted_at')
    
    context = {
        'all_feedback': all_feedback
    }
    return render(request, 'booking/manage_feedback.html', context)

@login_required
def redirect_after_login(request):
    if request.user.is_staff or request.user.is_superuser:
        return redirect('admin_dashboard')
    else:
        return redirect('home')


@login_required
def manage_users_view(request):
    if not request.user.is_staff: # Only staff can manage users
        return redirect('admin_dashboard')
    
    users = User.objects.all().order_by('username')
    return render(request, 'booking/manage_users.html', {'users': users})

# View to edit a specific user
@login_required
def edit_user_view(request, user_id):
    if not request.user.is_staff:
        return redirect('admin_dashboard')
    
    user_to_edit = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        
        user_to_edit.email = request.POST.get('email')
        user_to_edit.is_staff = 'is_staff' in request.POST
        user_to_edit.save()
        messages.success(request, f"User '{user_to_edit.username}' has been updated.")
        return redirect('manage_users')

    return render(request, 'booking/edit_user.html', {'user_to_edit': user_to_edit})

# View to delete a user
@login_required
def delete_user_view(request, user_id):
    if not request.user.is_staff:
        return redirect('admin_dashboard')

    user_to_delete = get_object_or_404(User, id=user_id)
    
    if request.user == user_to_delete:
        messages.error(request, "You cannot delete your own account.")
        return redirect('manage_users')

    user_to_delete.delete()
    messages.success(request, f"User '{user_to_delete.username}' has been deleted.")
    return redirect('manage_users')

@login_required
def manage_bookings_view(request):
    if not request.user.is_staff:
        return redirect('admin_dashboard')
    
    bookings = Booking.objects.all().order_by('-slot_datetime')
    return render(request, 'booking/manage_bookings.html', {'bookings': bookings})

# View to edit a specific booking's status
@login_required
def edit_booking_view(request, booking_id):
    if not request.user.is_staff:
        return redirect('admin_dashboard')
    
    booking_to_edit = get_object_or_404(Booking, id=booking_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')

        if new_status in [choice[0] for choice in STATUS_CHOICES]:
            booking_to_edit.status = new_status
            booking_to_edit.save()
            messages.success(request, f"Booking #{booking_to_edit.id} has been updated.")
        else:
            messages.error(request, "Invalid status selected.")
        return redirect('manage_bookings')


    return render(request, 'booking/edit_booking.html', {
        'booking_to_edit': booking_to_edit,
        'status_choices': STATUS_CHOICES
    })

# View to delete a booking
@login_required
def delete_booking_view(request, booking_id):
    if not request.user.is_staff:
        return redirect('admin_dashboard')

    booking_to_delete = get_object_or_404(Booking, id=booking_id)
    booking_to_delete.delete()
    messages.success(request, f"Booking #{booking_to_delete.id} has been deleted.")
    return redirect('manage_bookings')

@login_required
def manage_services_view(request):
    if not request.user.is_staff:
        return redirect('admin_dashboard')
    
    services = Service.objects.all().order_by('name')
    return render(request, 'booking/manage_services.html', {'services': services})

# View to add a new service or edit an existing one
@login_required
def add_edit_service_view(request, service_id=None):
    if not request.user.is_staff:
        return redirect('admin_dashboard')

    if service_id: # This means we are editing
        service = get_object_or_404(Service, id=service_id)
        form = ServiceForm(request.POST or None, instance=service)
    else: # This means we are adding a new one
        service = None
        form = ServiceForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Service has been saved successfully!')
        return redirect('manage_services')

    return render(request, 'booking/add_edit_service.html', {'form': form, 'service': service})

# View to delete a service
@login_required
def delete_service_view(request, service_id):
    if not request.user.is_staff:
        return redirect('admin_dashboard')

    service_to_delete = get_object_or_404(Service, id=service_id)
    service_to_delete.delete()
    messages.success(request, f"Service '{service_to_delete.name}' has been deleted.")
    return redirect('manage_services')