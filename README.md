# BuildConnect – A Material Trading and Rental Platform

BuildConnect is a full-stack multi-service web platform built with **Django** and **MySQL** connecting four user roles: **Customer**, **Seller**, **Driver**, and **Vehicle Owner**.

## Features & User Roles

- **Customer**: Browse/search materials and vehicles, place material orders (with atomic stock updates), cancel orders, submit vehicle rental requests, track order/rental history, and manage profile.
- **Seller**: Manage material listings, update stock and pricing, view incoming orders, update order status (`Pending` → `Confirmed` → `Delivered` / `Cancelled`), track earnings, and manage profile.
- **Driver**: Submit driving licence details and documents (validated PDF/image uploads), browse and apply for open driver jobs (with duplicate application prevention), track application status, view earnings, and update password.
- **Vehicle Owner**: Register and manage vehicles, upload vehicle images, toggle availability, accept/reject rental requests (with overlap protection), track completed rentals and earnings, and manage profile.

## Technology Stack

- **Backend**: Python, Django, Django ORM, Session-based Authentication
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, JavaScript

## Project Structure

- `config/` — Django project settings, URLs, WSGI/ASGI configuration
- `core/` — Main application (models, views, forms, decorators, URLs, tests, migrations)
- `templates/` — Role-based HTML templates (`customer/`, `seller/`, `driver/`, `owner/`)
- `static/` — CSS, JavaScript, and image assets
- `locale/` — Internationalization files

## Setup & Installation

1. **Clone the repository and activate virtual environment**:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   ```

2. **Configure environment variables**:
   Copy `.env.example` to `.env` and fill in your `SECRET_KEY` and MySQL credentials:
   ```bash
   cp .env.example .env
   ```

3. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

4. **Run the development server**:
   ```bash
   python manage.py runserver
   ```

5. **Run automated tests**:
   ```bash
   python manage.py test core
   ```

## Security Notes

- Database credentials and `SECRET_KEY` are loaded from environment variables (`.env` is gitignored).
- Role-based access control (`@role_required`) and object-ownership checks are enforced on backend views.
- File uploads (driver licences and vehicle images) are validated by extension and size (5 MB max).
- Production deployments should set `DEBUG=False`, configure `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, and serve over HTTPS.
