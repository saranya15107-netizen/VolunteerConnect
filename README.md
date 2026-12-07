# VolunteerConnect – Live Shift Planner

A Django volunteer coordination portal based on the supplied Cybernaut SRS 10. Includes volunteer registration, role-based dashboards, event/shift management, capacity and overlapping-shift validation, waitlists, attendance, announcements, audit history and periodic live availability refresh.

## 1. Run locally (Windows)

1. Install Python 3.12 or newer.
2. Extract this ZIP.
3. Open the extracted `VolunteerConnect` folder in VS Code.
4. Open Terminal in that folder and run:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

5. Open `http://127.0.0.1:8000` in your browser.

Local SQLite is used only for development. The deployed service uses PostgreSQL through `DATABASE_URL`.

## 2. First account and roles

- Register a normal account as Volunteer or Organizer.
- For Zone Lead or Administrator, create a Django superuser:
  `python manage.py createsuperuser`
- Sign in to `/admin/`, open Profiles, and change the user's role and zone.
- Admin site: `/admin/`

## 3. Deploy publicly with Render

1. Create a GitHub account if you do not already have one.
2. Create a new GitHub repository named `volunteerconnect`.
3. Upload the contents of this extracted folder (the files inside it, not the ZIP itself).
4. In Render, choose **New → Blueprint** and connect the GitHub repository.
5. Render reads `render.yaml`, creates the web service and PostgreSQL database, and deploys the application.
6. When deployment finishes, open the `onrender.com` URL shown by Render.
7. Create the first account, then promote an account to Administrator through the Django admin only after creating a superuser. For hosted production, set up the first admin using a one-time Render Shell command:
   `python manage.py createsuperuser`

The Render free plan may sleep when idle and cold-start on the next visit. Availability of free PostgreSQL plans can change by region/account; if Render no longer offers a free database, select an available database plan or use another PostgreSQL provider and set `DATABASE_URL`.

## 4. Features

- Multi-role user accounts: Volunteer, Organizer, Zone Lead, Administrator
- Event and shift creation
- Volunteer shift search
- Registration, cancellation and waitlist promotion
- Capacity validation and overlapping accepted-shift protection
- Dashboard with 15-second live availability polling
- Volunteer schedule
- Roster and attendance marking
- Zone-targeted or global announcements
- Audit log
- Django admin
- Automated basic model test

## 5. Important notes

- This is a ready-to-run student project starter, not a completed security audit or a claim of independent mentor acceptance.
- The app uses Django's authentication and CSRF protections. Configure real email verification, password reset email, rate limiting, backup and monitoring before using it with real volunteers.
- The dashboard refreshes by polling the server every 15 seconds; it is near-real-time, not a WebSocket push connection.
- Use synthetic/demo data for evaluation. Do not enter sensitive personal information.
- For a real deployment, set a strong `SECRET_KEY`, review `ALLOWED_HOSTS`, and configure the deployed domain in `CSRF_TRUSTED_ORIGINS` if needed.
