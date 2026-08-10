
from django import forms
from .models import Booking, House, RoommatePost, RoommatePreference


class HouseSubmissionForm(forms.ModelForm):
    class Meta:
        model = House
        fields = [
            "name", "description", "location", "price", "property_type",
            "bedrooms", "bathrooms", "furnished", "amenities", "available_from", "image",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "amenities": forms.TextInput(attrs={"placeholder": "Wi-Fi, parking, water, security"}),
            "available_from": forms.DateInput(attrs={"type": "date"}),
        }


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["move_in_date", "message"]
        widgets = {
            "move_in_date": forms.DateInput(attrs={"type": "date"}),
            "message": forms.Textarea(attrs={"rows": 4, "placeholder": "Tell the owner anything important..."}),
        }


class RoommatePreferenceForm(forms.ModelForm):
    class Meta:
        model = RoommatePreference
        fields = ["preferred_location", "min_budget", "max_budget", "property_type", "preferred_move_in", "notes"]
        widgets = {
            "preferred_move_in": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }


class RoommatePostForm(forms.ModelForm):
    class Meta:
        model = RoommatePost
        fields = ["post_type", "title", "description", "location", "budget", "property_type", "move_in_date"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "move_in_date": forms.DateInput(attrs={"type": "date"}),
        }


class ContactRequestForm(forms.Form):
    message = forms.CharField(
        required=False, widget=forms.Textarea(attrs={"rows": 3, "placeholder": "Introduce yourself..."}))
