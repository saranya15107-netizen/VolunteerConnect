from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction, IntegrityError
from django.db.models import Q, Count
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .models import Event, Shift, Signup, Attendance, Announcement, AuditLog
from .forms import RegisterForm, EventForm, ShiftForm, AnnouncementForm
from .permissions import roles_required

def audit(user, action, obj, details=""):
    AuditLog.objects.create(actor=user, action=action, object_type=obj.__class__.__name__,
                            object_id=obj.pk, details=details)

def register(request):
    if request.user.is_authenticated: return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your account is ready. Welcome to VolunteerConnect!")
        return redirect("dashboard")
    return render(request, "registration/register.html", {"form":form})

@login_required
def dashboard(request):
    role = request.user.profile.role
    shifts = Shift.objects.filter(is_published=True, ends_at__gte=timezone.now()).select_related("event")
    if role == "VOLUNTEER":
        shifts = shifts.exclude(signups__volunteer=request.user, signups__status__in=["ACCEPTED","WAITLISTED"])
    if role == "ZONE_LEAD" and request.user.profile.zone:
        shifts = shifts.filter(event__zone=request.user.profile.zone)
    my_signups = Signup.objects.filter(volunteer=request.user).exclude(status="CANCELLED").select_related("shift","shift__event")
    announcements = Announcement.objects.filter(active=True).filter(Q(zone="") | Q(zone=request.user.profile.zone))[:6]
    context = {
        "role":role, "upcoming":shifts[:8], "my_signups":my_signups[:8],
        "volunteer_count":User.objects.filter(profile__role="VOLUNTEER").count(),
        "shift_count":Shift.objects.filter(ends_at__gte=timezone.now()).count(),
        "signup_count":Signup.objects.filter(status="ACCEPTED").count(),
        "announcements":announcements,
    }
    return render(request, "core/dashboard.html", context)

@login_required
def shift_list(request):
    shifts = Shift.objects.filter(is_published=True, ends_at__gte=timezone.now()).select_related("event")
    q = request.GET.get("q","")
    if q: shifts = shifts.filter(Q(title__icontains=q)|Q(event__name__icontains=q)|Q(event__zone__icontains=q))
    if request.user.profile.role == "ZONE_LEAD" and request.user.profile.zone:
        shifts = shifts.filter(event__zone=request.user.profile.zone)
    return render(request, "core/shifts.html", {"shifts":shifts,"q":q})

@login_required
@roles_required("VOLUNTEER","ORGANIZER","ZONE_LEAD","ADMIN")
def signup_shift(request, pk):
    if request.method != "POST": return redirect("shifts")
    shift = get_object_or_404(Shift, pk=pk, is_published=True)
    if request.user.profile.role != "VOLUNTEER":
        messages.error(request, "Only volunteer accounts can register for shifts.")
        return redirect("shifts")
    with transaction.atomic():
        locked = Shift.objects.select_for_update().get(pk=shift.pk)
        existing = Signup.objects.filter(shift=locked, volunteer=request.user).first()
        if existing and existing.status != "CANCELLED":
            messages.warning(request, "You already have a registration for this shift.")
            return redirect("shifts")
        overlap = Signup.objects.filter(volunteer=request.user, status="ACCEPTED",
            shift__starts_at__lt=locked.ends_at, shift__ends_at__gt=locked.starts_at).exists()
        if overlap:
            messages.error(request, "This shift overlaps with another accepted shift in your schedule.")
            return redirect("shifts")
        if locked.accepted_count >= locked.capacity:
            status = "WAITLISTED"
        else:
            status = "ACCEPTED"
        if existing:
            existing.status = status
            existing.signed_up_at = timezone.now()
            existing.save()
        else:
            Signup.objects.create(shift=locked, volunteer=request.user, status=status)
        audit(request.user, "SHIFT_SIGNUP", locked, f"Registration status: {status}")
    messages.success(request, "Registration saved: " + status.title() + ".")
    return redirect("my_schedule")

@login_required
def my_schedule(request):
    signups = Signup.objects.filter(volunteer=request.user).exclude(status="CANCELLED").select_related("shift","shift__event")
    return render(request, "core/my_schedule.html", {"signups":signups})

@login_required
def cancel_signup(request, pk):
    signup = get_object_or_404(Signup, pk=pk, volunteer=request.user)
    if request.method == "POST":
        signup.status = "CANCELLED"
        signup.save()
        audit(request.user, "SIGNUP_CANCELLED", signup.shift, f"Signup ID {signup.pk}")
        # Promote the oldest waitlisted volunteer if a seat becomes free.
        with transaction.atomic():
            waiting = Signup.objects.select_for_update().filter(shift=signup.shift, status="WAITLISTED").order_by("signed_up_at").first()
            if waiting:
                conflict = Signup.objects.filter(volunteer=waiting.volunteer, status="ACCEPTED",
                    shift__starts_at__lt=signup.shift.ends_at, shift__ends_at__gt=signup.shift.starts_at).exists()
                if not conflict:
                    waiting.status = "ACCEPTED"
                    waiting.save()
        messages.success(request, "Your registration has been cancelled.")
    return redirect("my_schedule")

@login_required
@roles_required("ORGANIZER","ZONE_LEAD","ADMIN")
def manage_events(request):
    events = Event.objects.all().order_by("-created_at")
    return render(request, "core/manage_events.html", {"events":events})

@login_required
@roles_required("ORGANIZER","ZONE_LEAD","ADMIN")
def create_event(request):
    form = EventForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        event = form.save(commit=False); event.created_by = request.user; event.save()
        audit(request.user,"EVENT_CREATED",event)
        messages.success(request,"Event created.")
        return redirect("manage_events")
    return render(request,"core/form.html",{"form":form,"heading":"Create event"})

@login_required
@roles_required("ORGANIZER","ZONE_LEAD","ADMIN")
def create_shift(request):
    form = ShiftForm(request.POST or None)
    if request.user.profile.role == "ZONE_LEAD" and request.user.profile.zone:
        form.fields["event"].queryset = Event.objects.filter(zone=request.user.profile.zone)
    if request.method == "POST" and form.is_valid():
        shift = form.save()
        audit(request.user,"SHIFT_CREATED",shift)
        messages.success(request,"Shift created.")
        return redirect("manage_events")
    return render(request,"core/form.html",{"form":form,"heading":"Create shift"})

@login_required
@roles_required("ORGANIZER","ZONE_LEAD","ADMIN")
def roster(request, pk):
    shift = get_object_or_404(Shift, pk=pk)
    signups = shift.signups.select_related("volunteer").exclude(status="CANCELLED")
    return render(request,"core/roster.html",{"shift":shift,"signups":signups})

@login_required
@roles_required("ORGANIZER","ZONE_LEAD","ADMIN")
def mark_attendance(request, signup_id):
    signup = get_object_or_404(Signup, pk=signup_id)
    if request.method == "POST":
        present = request.POST.get("present") == "yes"
        Attendance.objects.update_or_create(signup=signup, defaults={"marked_by":request.user,"present":present})
        audit(request.user,"ATTENDANCE_MARKED",signup.shift,f"{signup.volunteer.username}: {'Present' if present else 'Absent'}")
        messages.success(request,"Attendance updated.")
    return redirect("roster", pk=signup.shift_id)

@login_required
@roles_required("ORGANIZER","ZONE_LEAD","ADMIN")
def announcements(request):
    form = AnnouncementForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False); item.created_by=request.user; item.save()
        audit(request.user,"ANNOUNCEMENT_CREATED",item)
        messages.success(request,"Announcement published.")
        return redirect("announcements")
    return render(request,"core/announcements.html",{"form":form,"items":Announcement.objects.all()})

@login_required
@roles_required("ADMIN","ORGANIZER","ZONE_LEAD")
def audit_history(request):
    logs = AuditLog.objects.select_related("actor")[:150]
    return render(request,"core/audit.html",{"logs":logs})

@login_required
def live_data(request):
    shifts = Shift.objects.filter(is_published=True, ends_at__gte=timezone.now()).select_related("event")[:30]
    data = [{"id":s.id,"title":s.title,"event":s.event.name,"zone":s.event.zone,
             "starts":timezone.localtime(s.starts_at).strftime("%d %b %Y, %I:%M %p"),
             "vacancies":s.vacancies,"capacity":s.capacity} for s in shifts]
    return JsonResponse({"updated":timezone.localtime().strftime("%I:%M:%S %p"),"shifts":data})

def home(request):
    if request.user.is_authenticated: return redirect("dashboard")
    return render(request,"core/home.html")
