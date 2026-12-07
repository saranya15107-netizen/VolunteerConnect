from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Event, Shift, Announcement, Profile

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=[("VOLUNTEER","Volunteer"),("ORGANIZER","Organizer")])
    zone = forms.CharField(max_length=100, required=False)
    class Meta:
        model = User
        fields = ["username","email","role","zone","password1","password2"]
    def save(self, commit=True):
        user = super().save(commit)
        user.email = self.cleaned_data["email"]
        user.save()
        user.profile.role = self.cleaned_data["role"]
        user.profile.zone = self.cleaned_data["zone"]
        user.profile.save()
        return user

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["name","description","zone","location"]
        widgets = {"description": forms.Textarea(attrs={"rows":3})}

class ShiftForm(forms.ModelForm):
    starts_at = forms.DateTimeField(input_formats=["%Y-%m-%dT%H:%M"], widget=forms.DateTimeInput(attrs={"type":"datetime-local"}))
    ends_at = forms.DateTimeField(input_formats=["%Y-%m-%dT%H:%M"], widget=forms.DateTimeInput(attrs={"type":"datetime-local"}))
    class Meta:
        model = Shift
        fields = ["event","title","starts_at","ends_at","capacity","is_published"]
    def clean(self):
        data = super().clean()
        start, end = data.get("starts_at"), data.get("ends_at")
        if start and end and end <= start: raise forms.ValidationError("End time must be after start time.")
        return data

class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ["title","message","zone","active"]
        widgets = {"message": forms.Textarea(attrs={"rows":4})}
