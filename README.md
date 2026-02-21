# Prime Kitchen (Django + SQLite)

This project converts the provided single-page HTML into a multi-page Django site with dynamic content managed via a customized Django admin panel.

## Features
- Pages: Home, Services, Menu, About, Clients, Feedback, Contact
- Dynamic content in admin: services, menu categories/items, testimonials, client stats, payment methods, dealers, site settings
- Session-based cart + checkout (stores orders in SQLite)
- Customized admin branding + CSS

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo  # optional demo content

python manage.py runserver
```

Visit:
- Site: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

## API (REST)

Base prefix: `/api/v1/`

### Swagger / OpenAPI
- Swagger UI: `/api/docs/`
- Schema: `/api/schema/`

### Auth (JWT + Email verification code)
- `POST /api/v1/auth/register/` (name, email, phone, password)
- `POST /api/v1/auth/verify/` (email, code) → returns JWT
- `POST /api/v1/auth/resend-code/` (email)
- `POST /api/v1/auth/login/` (email, password) → returns JWT
- `GET  /api/v1/auth/me/` (JWT)

### Password reset (email code)
- `POST /api/v1/auth/password-reset/request/` (email)
- `POST /api/v1/auth/password-reset/confirm/` (email, code, new_password)

### Media
- `POST /api/v1/media/` (multipart upload, JWT)
- `GET /api/v1/media/` (JWT)

### Role-based access control (RBAC)
- Public read is enabled for most content.
- Write access for content CRUD: **Admin/Manager**.
- Admin user management: `GET/PUT/PATCH /api/v1/admin/users/` (Admin/Manager only)

### Rate limiting
Auth endpoints are protected by DRF `ScopedRateThrottle` (configure in `primekitchen/settings.py`).
