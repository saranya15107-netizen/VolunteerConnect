from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("shifts/", views.shift_list, name="shifts"),
    path("shifts/<int:pk>/signup/", views.signup_shift, name="signup_shift"),
    path("schedule/", views.my_schedule, name="my_schedule"),
    path("schedule/<int:pk>/cancel/", views.cancel_signup, name="cancel_signup"),
    path("manage/events/", views.manage_events, name="manage_events"),
    path("manage/events/create/", views.create_event, name="create_event"),
    path("manage/shifts/create/", views.create_shift, name="create_shift"),
    path("manage/shifts/<int:pk>/roster/", views.roster, name="roster"),
    path("manage/signup/<int:signup_id>/attendance/", views.mark_attendance, name="mark_attendance"),
    path("announcements/", views.announcements, name="announcements"),
    path("audit/", views.audit_history, name="audit_history"),
    path("api/live/", views.live_data, name="live_data"),
]
