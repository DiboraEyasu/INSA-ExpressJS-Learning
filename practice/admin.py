
from django.contrib import admin
from .models import Booking, ContactRequest, House, Notification, Practice, RoommatePost, RoommatePreference


@admin.register(House)
class HouseAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "price", "property_type", "status", "created_by", "created_at")
    list_filter = ("status", "property_type", "furnished")
    search_fields = ("name", "location", "created_by__username")
    list_editable = ("status",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("house", "user", "move_in_date", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("house__name", "user__username")


admin.site.register(Practice)
admin.site.register(RoommatePreference)
admin.site.register(RoommatePost)
admin.site.register(ContactRequest)
admin.site.register(Notification)
