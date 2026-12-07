from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from .models import Event, Shift, Signup

class SignupModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="volunteer", password="Testpass123!")
        self.event = Event.objects.create(name="Community Day", created_by=self.user)
        self.shift = Shift.objects.create(event=self.event, title="Morning shift",
            starts_at=timezone.now()+timedelta(days=1),
            ends_at=timezone.now()+timedelta(days=1,hours=2), capacity=1)
    def test_shift_vacancies(self):
        self.assertEqual(self.shift.vacancies, 1)
        Signup.objects.create(shift=self.shift, volunteer=self.user, status="ACCEPTED")
        self.assertEqual(self.shift.vacancies, 0)
