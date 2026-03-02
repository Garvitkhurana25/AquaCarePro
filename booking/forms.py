# In booking/forms.py

from django import forms
from .models import Service, Booking, Feedback, UserProfile
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
import datetime


class SignUpForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super(SignUpForm, self).__init__(*args, **kwargs)
        common_classes = "shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline"
        self.fields['username'].widget.attrs.update({'class': common_classes})
        self.fields['password1'].widget.attrs.update({'class': common_classes})
        self.fields['password2'].widget.attrs.update({'class': common_classes})
        
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username',)


class BookingForm(forms.ModelForm):
    
    services = forms.ModelMultipleChoiceField(
        queryset=Service.objects.filter(is_bookable=True),
        widget=forms.CheckboxSelectMultiple,
        required=True
    )
    
    slot_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    slot_time = forms.ChoiceField()
    include_interior_wash = forms.BooleanField(required=False)
    addon_choice = forms.ChoiceField(
        choices=Booking.AddonChoices.choices,
        widget=forms.RadioSelect,
        required=False
    )

    class Meta:
        model = Booking
        
        fields = [
            'vehicle_type', 
            'services', 
            'include_interior_wash', 
            'addon_choice',
            'slot_date',
        ]

    def __init__(self, *args, **kwargs):
        time_slots = kwargs.pop('time_slots', [])
        super(BookingForm, self).__init__(*args, **kwargs)
        self.fields['slot_time'].choices = time_slots

        
        common_classes = "shadow-sm border rounded w-full py-2 px-3 text-gray-700"
        for field_name, field in self.fields.items():
            if field_name not in ['include_interior_wash', 'addon_choice', 'services']:
                field.widget.attrs.update({'class': common_classes})


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.RadioSelect(
                choices=[(i, str(i)) for i in range(1, 6)],
                attrs={'class': 'flex space-x-2'}
            ),
            'comment': forms.Textarea(
                attrs={'rows': 4, 'placeholder': 'Share your experience...'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super(FeedbackForm, self).__init__(*args, **kwargs)
        common_classes = "shadow-sm border rounded w-full py-2 px-3 text-gray-700"
        self.fields['comment'].widget.attrs.update({'class': common_classes})

class UserProfileForm(forms.ModelForm):
    email = forms.EmailField()

    class Meta:
        model = UserProfile
        fields = ['address', 'phone_number']

    def __init__(self, *args, **kwargs):
        super(UserProfileForm, self).__init__(*args, **kwargs)

        common_classes = "shadow-sm border rounded w-full py-2 px-3 text-gray-700"
        self.fields['email'].widget.attrs.update({'class': common_classes})
        self.fields['address'].widget.attrs.update({'class': common_classes})
        self.fields['phone_number'].widget.attrs.update({'class': common_classes})


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['name', 'slug', 'description', 'price_info', 'is_bookable']

    def __init__(self, *args, **kwargs):
        super(ServiceForm, self).__init__(*args, **kwargs)

        common_classes = "shadow-sm border rounded w-full py-2 px-3 text-gray-700"
        for field_name, field in self.fields.items():
            if field_name != 'is_bookable': 
                field.widget.attrs.update({'class': common_classes})