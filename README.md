# BloggingWebsite — integrated release

This release keeps the existing React 18 + Django REST Framework + SQLite architecture and extends the existing project rather than replacing it. The signup screen and registration endpoint remain in place; signup never accepts staff/superuser privileges from the browser.

## Included functionality

1. JWT access/refresh authentication (20-minute access tokens, 7-day rotating refresh tokens and blacklist support).
2. XSS-safe rendering: post/comment/profile content is rendered as React text, not injected HTML. Security headers and a restrictive CSP are added.
3. Staff/admin account creation: `createsuperuser` for the first administrator; authenticated staff can create normal/staff accounts from the custom dashboard. Public signup cannot elevate privileges.
4. Production security defaults: environment-based secret, restricted hosts/CORS, HTTPS-only secure cookies/HSTS in production, nosniff, frame denial and throttling.
5. Post likes with unique per-user constraints.
6. Comments with author/owner/admin deletion rules.
7. Profile editing (name, bio, website) and image upload (JPEG/PNG/WebP, max 5 MB).
8. Author following and browser-native social sharing/link copy.
9. In-app notifications for likes, comments and new followers.
10. Server-side pagination, plus password reset tokens that expire after 30 minutes and are single-use.
11. Custom staff dashboard with metrics, recent activity and staff account creation.

## Project layout

- `frontend/` — React application.
- `backend/` — Django project, API and SQLite database.
- `backend/blog/migrations/0003_social_profile_and_notifications.py` — additive migration; existing user/post rows are retained.

## Backend installation (Windows PowerShell)

```powershell
cd backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

On macOS/Linux use `python3 -m venv .venv`, `source .venv/bin/activate`, then the same pip and Django commands. The API is at `http://127.0.0.1:8000/api/`; Django admin is at `http://127.0.0.1:8000/admin/`.

The existing SQLite database file is retained in the project. Back it up before migrating:

```bash
cp db.sqlite3 db.sqlite3.backup
python manage.py migrate
```

If starting with an empty database, run `python manage.py migrate` first. Optional demo data: `python manage.py seed_data` (the seed command is for local development only).

## Frontend installation

Open another terminal:

```bash
cd frontend
npm install
npm start
```

React runs at `http://localhost:3000`. Its API base URL uses the existing `frontend/src/utils/baseURL.js` convention (port 3000 maps to 8000).

## First administrator

Create the first superuser from the backend terminal:

```bash
python manage.py createsuperuser
```

Sign in through the app using that account. The custom Admin link appears for staff users. Staff can create accounts and grant staff dashboard access there. Only a superuser created through the trusted management command or Django admin can grant superuser status.

## API overview

All endpoints except registration, login, refresh, password-reset, and public-profile lookup require `Authorization: Bearer <access-token>`.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register/` | Existing signup, returns JWT pair |
| POST | `/api/auth/login/` | Login, returns JWT pair |
| POST | `/api/auth/refresh/` | Rotate refresh token |
| GET | `/api/auth/me/` | Current account |
| GET/POST | `/api/posts/` | Paginated listing / create |
| GET/PUT/DELETE | `/api/posts/{id}/` | Read/update/delete post |
| GET | `/api/posts/my-posts/` | Current user's posts |
| POST/DELETE | `/api/posts/{id}/like/` | Like/unlike |
| GET/POST | `/api/posts/{id}/comments/` | List/create comments |
| DELETE | `/api/comments/{id}/` | Delete own/post-owner/admin comment |
| GET/PATCH | `/api/profile/` | Read/update profile and avatar |
| GET | `/api/users/{id}/` | Public author profile |
| POST/DELETE | `/api/users/{id}/follow/` | Follow/unfollow author |
| GET/POST | `/api/notifications/` | List / mark notifications read |
| POST | `/api/auth/password-reset/` | Request reset email |
| POST | `/api/auth/password-reset/confirm/` | Confirm reset token |
| GET | `/api/admin/dashboard/` | Staff dashboard metrics |
| POST | `/api/admin/users/` | Staff creates account / staff account |

Post listing accepts `page`, `page_size` (max 30), `category` and `search` query parameters. The response includes `posts` and `pagination` metadata.

## Password reset email

For local development Django uses the console email backend by default. The reset endpoint includes a `development_token` only while `DEBUG=1`, so local testing is possible. For production, configure SMTP using `backend/.env.example` values (and load environment variables in your process manager). The user receives a 30-minute reset link. Do not use the development token in production.

## Production configuration

Copy `.env.example` to your deployment environment and set a unique `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, correct allowed hosts, frontend CORS origin, SMTP settings and persistent database/media paths. Production startup intentionally fails if the development secret is left in place. Terminate HTTPS at a trusted reverse proxy, serve React/static/media through a production web server, and keep the SQLite file on persistent storage with regular backups. For multiple application workers or high write concurrency, plan a separately tested database migration before moving away from SQLite.

Do not commit real `.env` files or credentials. LocalStorage is used for bearer tokens in this client; keep the application free of untrusted HTML sinks and consider an HttpOnly-cookie session design if your deployment requires stronger token-at-rest protection.

## Verification checklist

Backend:

```bash
cd backend
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
pytest -q
```

Frontend:

```bash
cd frontend
npm test -- --watchAll=false
npm run build
```

Manual test flow:

1. Sign up a normal user; verify JWT tokens are stored and the user can sign in again.
2. Call `POST /api/posts/` without a bearer token; expect `401`. Call with a valid bearer token; expect `201`.
3. Create a post containing `<script>alert(1)</script>`; open it and verify it is displayed as literal text and never executes.
4. Like/unlike, add a comment, follow another author, and verify notifications are created for the recipient.
5. Update profile details and upload a JPEG/PNG/WebP image under 5 MB; verify the profile endpoint returns its media URL. Try an unsupported file or oversized file; expect `400`.
6. Create more than nine posts; verify page navigation and server pagination metadata.
7. Request a password reset, use the development token locally or emailed production link, then verify the token cannot be reused and expires after 30 minutes.
8. Create a superuser with `createsuperuser`; verify the dashboard is visible to staff and returns `403` to ordinary users. Verify public signup cannot create staff/superusers.
9. Verify refresh rotation works after access-token expiry and an invalid/expired refresh token requires login.

## Notes

- This release preserves the current API response conventions (`user`, `post`, `posts`, `_id`, `createdAt`) where practical.
- Existing plaintext demo passwords, if present in the old SQLite file, are upgraded to Django password hashes on the next successful login. New passwords are always hashed.
- Existing `x-user-id` authentication has been removed. A client-supplied user ID is not an authentication credential.
- Browser rendering intentionally treats post content as text for XSS safety; Markdown source is preserved as text rather than being passed through unsafe HTML rendering.
