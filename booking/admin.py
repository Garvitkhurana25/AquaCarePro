from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Service, Booking, Feedback, UserProfile




class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'


class UserAdmin(BaseUserAdmin):
    inlines = [UserProfileInline]


admin.site.unregister(User)
admin.site.register(User, UserAdmin)



@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'price_info', 'is_bookable')

    prepopulated_fields = {'slug': ('name',)}




@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_services', 'slot_datetime', 'vehicle_type', 'status')
    list_filter = ('status', 'vehicle_type', 'slot_datetime')
    search_fields = ('user__username', 'user__email')
    actions = ['mark_as_completed']


    @admin.action(description='Mark selected bookings as Completed')
    def mark_as_completed(self, request, queryset):
        queryset.update(status='COMPLETED')
        self.message_user(request, "Selected bookings have been marked as completed.")

    def get_services(self, obj):
        return ", ".join([s.name for s in obj.services.all()])
    get_services.short_description = 'Services'




@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('booking', 'rating', 'submitted_at')

    readonly_fields = ('booking', 'submitted_at')
