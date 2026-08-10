
# Kiray House Rentals — Full-stack Django

Kiray is now structured as a Django full-stack rental platform.

## What is included

- Public house browsing with search and property-type filtering.
- Full house details and booking restricted to signed-in users.
- Email/password authentication through django-allauth.
- Optional Google sign-in/sign-up through Google OAuth.
- User dashboard for submitted houses, bookings and notifications.
- User house submissions stay **pending** until a staff admin approves them.
- Staff dashboard for house approval/rejection and rental request decisions.
- Notifications for admins and users.
- Roommate preferences saved to the database.
- Roommate community posts and connection requests.
- Approved houses can trigger notifications to users whose saved preferences match the listing.
- Existing Kiray earth-tone colors are preserved: `#381d01`, `#a0522d`, `#8b5a2b`, `#f3ff88`, `#2e7d32`.
- Responsive UI with hover motion, entrance animation, cards, panels and mobile layouts.

## Run locally

Create a new virtual environment (do not use the old `venv` folder from the original project):

```bash
python -m venv env
```

Windows Git Bash:

```bash
source env/Scripts/activate
```

Install:

```bash
pip install -r requirements.txt
```

Apply database migrations:

```bash
python manage.py migrate
```

Create an admin:

```bash
python manage.py createsuperuser
```

Run:

```bash
python manage.py runserver
```

Open:

- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/admin/`
- `http://127.0.0.1:8000/admin-dashboard/`

## Google sign-in

Google OAuth needs credentials from a Google Cloud OAuth client.

Set:

```text
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret
```

For local development, configure the OAuth redirect URI as:

```text
http://127.0.0.1:8000/accounts/google/login/callback/
```

The Google button is automatically shown only when `GOOGLE_CLIENT_ID` is configured.

## Admin workflow

1. User creates an account.
2. User submits a house from `/dashboard/submit-house/`.
3. House is stored as `pending`.
4. Staff receives a notification.
5. Staff approves or rejects it from `/admin-dashboard/houses/`.
6. Approved houses become public.
7. Matching saved roommate preferences receive a notification.
8. Signed-in renters can open details and submit a booking request.
9. Staff receives a booking notification and can approve/reject it.
10. The renter receives the decision.

## Important production changes later

Before deployment:
- move `SECRET_KEY` and OAuth credentials to environment variables;
- set `DEBUG=0`;
- configure `ALLOWED_HOSTS`;
- use PostgreSQL instead of SQLite;
- configure a real email provider;
- add object storage for uploaded house images;
- add stronger moderation/rate limiting around public posts and contact requests.
