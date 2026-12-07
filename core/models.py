from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Profile(models.Model):
    ROLE_CHOICES = [
        ("VOLUNTEER", "Volunteer"), ("ORGANIZER", "Organizer"),
        ("ZONE_LEAD", "Zone Lead"), ("ADMIN", "Administrator"),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="VOLUNTEER")
    zone = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    def __str__(self): return f"{self.user.username} ({self.role})"

class Event(models.Model):
    name = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    zone = models.CharField(max_length=100, default="General")
    location = models.CharField(max_length=180, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name="created_events")
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class Shift(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="shifts")
    title = models.CharField(max_length=160)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    capacity = models.PositiveIntegerField(default=1)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["starts_at"]
    def __str__(self): return f"{self.title} — {self.starts_at:%d %b %H:%M}"
    @property
    def accepted_count(self):
        return self.signups.filter(status="ACCEPTED").count()
    @property
    def vacancies(self):
        return max(self.capacity - self.accepted_count, 0)

class Signup(models.Model):
    STATUS = [("ACCEPTED", "Accepted"), ("WAITLISTED", "Waitlisted"), ("CANCELLED", "Cancelled")]
    shift = models.ForeignKey(Shift, on_delete=models.CASCADE, related_name="signups")
    volunteer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="shift_signups")
    status = models.CharField(max_length=15, choices=STATUS, default="ACCEPTED")
    signed_up_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["shift", "volunteer"], name="unique_volunteer_shift")]
    def __str__(self): return f"{self.volunteer.username} / {self.shift.title}"

class Attendance(models.Model):
    signup = models.OneToOneField(Signup, on_delete=models.CASCADE, related_name="attendance")
    marked_by = models.ForeignKey(User, on_delete=models.PROTECT)
    present = models.BooleanField(default=True)
    marked_at = models.DateTimeField(auto_now=True)

class Announcement(models.Model):
    title = models.CharField(max_length=160)
    message = models.TextField()
    zone = models.CharField(max_length=100, blank=True, help_text="Leave blank to show to everyone")
    created_by = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)
    class Meta: ordering = ["-created_at"]

class AuditLog(models.Model):
    actor = models.ForeignKey(User, on_delete=models.PROTECT)
    action = models.CharField(max_length=80)
    object_type = models.CharField(max_length=80)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created_at"]
