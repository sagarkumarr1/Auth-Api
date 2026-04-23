
# 🚀 Shopora Backend API: Enterprise-Grade Authentication & Access Management System

Welcome to the official repository of the **Shopora Backend Architecture**. This project serves as the foundational core for a premium, independent e-commerce platform. It is a highly scalable, secure, and modern backend system engineered with advanced Python backend technologies. 

Built on top of Django and Django REST Framework (DRF), this system replaces the outdated, monolithic authentication approaches with a modern, decoupled, and highly secure Role-Based Access Control (RBAC) architecture. It completely overhauls the default Django `User` model to provide a seamless, dual-authentication experience (Email and Mobile) while enforcing strict brute-force protection and dynamic JWT-based session management.

---

## 📑 Table of Contents

1. [Project Overview & Philosophy](#1-project-overview--philosophy)
2. [Core Features & Capabilities](#2-core-features--capabilities)
3. [Technology Stack](#3-technology-stack)
4. [System Architecture & Design Decisions](#4-system-architecture--design-decisions)
5. [Complete Folder Structure](#5-complete-folder-structure)
6. [Local Environment Setup (Step-by-Step)](#6-local-environment-setup-step-by-step)
7. [Comprehensive API Documentation](#7-comprehensive-api-documentation)
8. [Role-Based Access Control (RBAC) Details](#8-role-based-access-control-rbac-details)
9. [Security Mechanisms & Threat Mitigation](#9-security-mechanisms--threat-mitigation)
10. [Password Management & OTP Flow](#10-password-management--otp-flow)
11. [Integrated Frontend Testing UI](#11-integrated-frontend-testing-ui)
12. [Deployment Checklist](#12-deployment-checklist)
13. [Troubleshooting & FAQs](#13-troubleshooting--faqs)
14. [Developer Details](#14-developer-details)

---

## 1. Project Overview & Philosophy

In the modern web ecosystem, standard username-password authentication is no longer sufficient. Users expect flexibility, while administrators require granular security controls. This project was conceptualized to solve three major backend challenges:
* **Frictionless Onboarding:** Removing the mandatory `username` field and allowing users to authenticate via their Email ID or Mobile Number dynamically.
* **Hierarchical Security:** Implementing a Zero-Trust architecture where every API endpoint strictly verifies the user's explicit role (Admin, Manager, or Employee) before serving data.
* **Threat Resistance:** Automating defenses against credential stuffing and brute-force attacks at the application layer.

This system is designed with robust system architecture principles, ensuring that as the platform scales to handle thousands of concurrent transactions, the authentication bottleneck is practically eliminated.

---

## 2. Core Features & Capabilities

* **Custom User Model:** A fully overridden Django `AbstractUser` model. `username` is permanently removed. The primary identifier is `email`, tightly coupled with an optional but unique `mobile` field.
* **Smart Dual-Authentication Engine:** A custom authentication backend (`EmailOrMobileBackend`) that intelligently routes login requests by checking if the incoming credential matches an email address pattern or a mobile number pattern.
* **Stateless JWT Authentication:** Powered by `rest_framework_simplejwt`. Issues short-lived Access Tokens (15 minutes) and rotating Refresh Tokens (7 days), immediately blacklisting old tokens upon rotation to prevent replay attacks.
* **Role-Based Access Control (RBAC):** Custom DRF permission classes (`IsAdminUser`, `IsManagerUser`) that intercept requests and validate the embedded token role against the required endpoint role.
* **Automated Brute-Force Protection:** Integrated with `django-axes`. Automatically locks out IP addresses and user accounts after 5 consecutive failed login attempts, initiating a strict cool-off period.
* **Modern OTP-Based Password Recovery:** Deprecates long, clunky reset links in favor of secure, time-sensitive 6-digit OTPs dispatched directly to the user's email via SMTP.
* **Auto-Generated OpenAPI Documentation:** Integrated with `drf-spectacular` to provide a real-time Swagger UI interface for seamless frontend collaboration and API testing.
* **CORS Enabled:** Fully configured `django-cors-headers` to accept cross-origin requests from decoupled React, Vue, or vanilla JavaScript frontend applications.

---

## 3. Technology Stack

### Core Backend
* **Language:** Python 3.12+
* **Framework:** Django 6.x
* **API Toolkit:** Django REST Framework (DRF)
* **Database:** SQLite3 (Local/Development) / Ready for PostgreSQL (Production)

### Security & Authentication
* **Tokens:** `djangorestframework-simplejwt`
* **Attack Mitigation:** `django-axes`
* **Password Reset:** `django-rest-passwordreset`
* **Cross-Origin:** `django-cors-headers`

### Documentation & Tooling
* **API Specs:** `drf-spectacular` (OpenAPI 3.0)
* **Testing Frontend:** Vanilla JS, Tailwind CSS, SweetAlert2 (Single-file `index.html`)

---

## 4. System Architecture & Design Decisions

### Why a Custom User Model?
By default, Django relies heavily on the `username` field. For a modern e-commerce platform, forcing a user to remember a unique username creates friction. By implementing `BaseUserManager`, we enforce `email` as the `USERNAME_FIELD`. Furthermore, we embedded a `role` attribute directly into the user model. This avoids the overhead of querying separate `Group` tables on every API call, ensuring microsecond response times during authorization checks.

### The Authentication Flow
1.  The client submits credentials to `/api/login/`.
2.  The request hits the `EmailOrMobileBackend`.
3.  The database executes a complex `Q` object query: `Q(email=username) | Q(mobile=username)`.
4.  Upon success, the `MyTokenObtainPairSerializer` generates a JWT.
5.  *Crucial Step:* The payload of the JWT is intercepted and injected with custom claims: `role`, `email`, and `full_name`. This allows the frontend to render user-specific UI components without needing to make a secondary `/api/me/` network request.

---

## 5. Complete Folder Structure

Understanding the repository layout is critical for seamless navigation.

```text
shopora_backend/
│
├── manage.py                   # Django execution script
├── db.sqlite3                  # Development database
├── debug.log                   # Application logging file
├── requirements.txt            # Dependency definitions
│
├── jwtproject/                 # Main Project Configuration
│   ├── __init__.py
│   ├── asgi.py                 # Async server gateway interface
│   ├── settings.py             # Core settings (Axes, JWT, SMTP configured here)
│   ├── urls.py                 # Root URL router (Swagger, API routes)
│   └── wsgi.py                 # Web server gateway interface
│
├── jwtapp/                     # Core Authentication Application
│   ├── __init__.py
│   ├── admin.py                # Custom UserAdmin interface configuration
│   ├── apps.py
│   ├── backends.py             # Logic for Email/Mobile dual authentication
│   ├── models.py               # AbstractUser implementation
│   ├── permissions.py          # Custom RBAC validation classes
│   ├── serializers.py          # Data transformation & validation logic
│   ├── urls.py                 # App-specific API endpoints
│   ├── utils.py                # Global custom exception handlers
│   └── views.py                # Business logic and endpoint controllers
│
└── frontend_test/
    └── index.html              # Fully functional Tailwind + JS testing interface
```

---

## 6. Local Environment Setup (Step-by-Step)

Follow these explicit instructions to mirror the development environment on your local machine.

### Step 6.1: Prerequisites
Ensure you have the following installed on your system:
* Python 3.10 or higher (`python --version`)
* Pip (Python package installer)
* Git

### Step 6.2: Clone & Isolate
It is highly recommended to isolate the project dependencies using a virtual environment to avoid global package conflicts.

```bash
# Clone the repository
git clone https://github.com/yourusername/shopora-backend.git
cd shopora-backend

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 6.3: Install Dependencies
```bash
pip install -r requirements.txt
```
*(If `requirements.txt` is missing, manually install: `pip install django djangorestframework djangorestframework-simplejwt django-cors-headers django-axes django-rest-passwordreset drf-spectacular`)*

### Step 6.4: Environment Configuration (SMTP)
For the OTP password reset feature to work, the application requires SMTP credentials. In `jwtproject/settings.py`, locate the email configuration and update it:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_USE_TLS = True
EMAIL_PORT = 587
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-16-digit-app-password' # Do not use your regular password
```

### Step 6.5: Database Initialization
Apply the migrations to build the SQLite database schema, including the custom user model and Django Axes tracking tables.

```bash
python manage.py makemigrations jwtapp
python manage.py migrate
```

### Step 6.6: Create the Master Admin (Superuser)
You must create an initial admin account to access the backend interface.

```bash
python manage.py createsuperuser
# Prompt: Email address: admin@shopora.com
# Prompt: Full name: System Admin
# Prompt: Password: [SecurePassword]
```

### Step 6.7: Launch the Server
```bash
python manage.py runserver
```
The application is now actively listening at `http://127.0.0.1:8000/`.

---

## 7. Comprehensive API Documentation

For interactive testing, navigate to `http://127.0.0.1:8000/api/docs/` in your browser to access the automated Swagger UI. Below is the detailed technical specification for the endpoints.

### Authentication Endpoints

#### 1. Register a New User
* **Endpoint:** `/api/register/`
* **Method:** `POST`
* **Description:** Creates a new user. For security reasons, the `role` is hardcoded to `employee` at creation. Only an Admin can elevate this role later.
* **Request Body (JSON):**
    ```json
    {
        "full_name": "Sagar Kumar",
        "email": "sagar@example.com",
        "mobile": "9876543210",
        "password": "StrongPassword123!"
    }
    ```
* **Success Response (201 Created):** User object data.

#### 2. User Login (Obtain JWT)
* **Endpoint:** `/api/login/`
* **Method:** `POST`
* **Description:** Accepts either an email or mobile number in the `email` key. Returns custom-injected JWTs.
* **Request Body (JSON):**
    ```json
    {
        "email": "9876543210", 
        "password": "StrongPassword123!"
    }
    ```
* **Success Response (200 OK):**
    ```json
    {
        "refresh": "eyJ0eXAi...",
        "access": "eyJ0eXAi...",
        "role": "employee",
        "email": "sagar@example.com",
        "full_name": "Sagar Kumar"
    }
    ```

#### 3. Refresh Access Token
* **Endpoint:** `/api/token/refresh/`
* **Method:** `POST`
* **Description:** Submits a valid refresh token to obtain a new access token.

#### 4. Secure Logout
* **Endpoint:** `/api/logout/`
* **Method:** `POST`
* **Headers Required:** `Authorization: Bearer <access_token>`
* **Description:** Blacklists the provided refresh token, effectively killing the session backend-side.

---

### Dashboard & RBAC Endpoints

All endpoints below require the `Authorization` header. Format: `Bearer <your_access_token>`.

#### 5. Basic Protected Data
* **Endpoint:** `/api/protected/`
* **Method:** `GET`
* **Permissions:** `IsAuthenticated`
* **Access:** Any valid logged-in user (Employee, Manager, Admin).

#### 6. Manager Dashboard Data
* **Endpoint:** `/api/manager-dashboard/`
* **Method:** `GET`
* **Permissions:** `IsAuthenticated` & `IsManagerUser`
* **Access:** Only users with `role='manager'` (or 'admin' if configured hierarchically).
* **Error Response (403 Forbidden):** If accessed by an Employee.

#### 7. Admin Control Data
* **Endpoint:** `/api/admin-dashboard/`
* **Method:** `GET`
* **Permissions:** `IsAuthenticated` & `IsAdminUser`
* **Access:** Strictly limited to `role='admin'`.

---

## 8. Role-Based Access Control (RBAC) Details

The authorization logic is physically separated from the business logic views. We utilize custom permission classes located in `jwtapp/permissions.py`.

```python
# Conceptual Example of Custom Permission
from rest_framework import permissions

class IsManagerUser(permissions.BasePermission):
    message = "Access Denied. Operational level: Manager required."
    
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'manager')
```
To utilize this in any view, simply declare it in the `permission_classes` tuple:
`permission_classes = [IsAuthenticated, IsManagerUser]`

Changing a user's role:
1. Navigate to `http://127.0.0.1:8000/admin/`.
2. Log in with Superuser credentials.
3. Click on "Users", select the target user.
4. Under "Personal Info", change the dropdown Role from Employee to Manager/Admin. Save.

---

## 9. Security Mechanisms & Threat Mitigation

### Brute-Force Lockout (Django Axes)
To defend against automated bot attacks attempting to guess passwords, `django-axes` is deeply integrated.
* **Configuration (`settings.py`):**
    * `AXES_FAILURE_LIMIT = 5`: Triggers a total account/IP lockout after 5 consecutive failed attempts.
    * `AXES_COOLOFF_TIME = 1`: The lockout lasts exactly 1 hour.
    * `AXES_RESET_ON_SUCCESS = True`: If a user logs in successfully on the 4th attempt, the failure counter resets to zero.
* **Admin Intervention:** If a legitimate user is locked out, the administrator can flush the locks via terminal: `python manage.py axes_reset`.

### Custom Exception Handling
A specialized utility (`jwtapp/utils.py`) intercepts unhandled backend errors and formats them into clean, sanitized JSON responses. This prevents Django's default HTML error pages from exposing stack traces and sensitive database information to the client side during a 500 Internal Server Error.

---

## 10. Password Management & OTP Flow

The system features a state-of-the-art password recovery mechanism. Instead of relying on obscure, long hash URLs sent via email, the system dispatches a clean, 6-digit One Time Password (OTP).

### The Technical Flow:
1.  **Request:** Client POSTs an email to `/api/password_reset/`.
2.  **Generation:** The backend verifies the email. `django_rest_passwordreset` utilizes the `RandomNumberTokenGenerator` to create a 6-digit OTP (e.g., `839102`).
3.  **Dispatch:** A Django signal (`reset_password_token_created`) is triggered in `views.py`. This signal captures the token and fires the `send_mail` function via the configured SMTP server.
4.  **Verification:** The user receives the email, and submits the OTP along with a new password via a POST request to `/api/password_reset/confirm/`. The database updates the hashed password seamlessly.

---

## 11. Integrated Frontend Testing UI

To prove the robustness of the backend architecture without requiring a massive React/Next.js setup, a comprehensive, single-file frontend (`index.html`) is provided. 

**Features of the Testing UI:**
* **Glassmorphism UI:** Designed with Tailwind CSS for a professional look.
* **State Management:** Stores JWTs in browser `localStorage`.
* **Dynamic Rendering:** Parses the base64 JWT payload in JavaScript to dynamically display the user's name and role on the dashboard.
* **RBAC Simulation:** Contains interactive buttons to fetch Normal, Manager, and Admin data. If a user lacks the proper role, a `SweetAlert2` modal gracefully handles the HTTP 403 response.
* **Integrated OTP Flow:** Features a "Forgot Password" link that chains two SweetAlert modal popups together—one for capturing the email, and a subsequent one for verifying the OTP and injecting the new password.

**How to use:** Simply double-click the `index.html` file to open it in Chrome/Edge while the Django server is running locally.

---

## 12. Deployment Checklist

Before moving this application from localhost to a production environment (like AWS EC2, DigitalOcean, or Heroku), ensure the following architectural steps are taken:

1.  **Environment Variables:** Never hardcode secrets. Move `SECRET_KEY`, `DEBUG`, `EMAIL_HOST_PASSWORD`, and Database credentials into a `.env` file and read them using `python-dotenv`.
2.  **Toggle Debug Mode:** Set `DEBUG = False` in `settings.py`.
3.  **Allowed Hosts:** Update `ALLOWED_HOSTS` to include your production domain (e.g., `['api.shopora.com']`).
4.  **Database Migration:** Swap SQLite3 for a robust, concurrent database engine like PostgreSQL.
5.  **Static Files:** Run `python manage.py collectstatic` and configure Nginx or AWS S3 to serve static assets (critical for the Django Admin panel UI).
6.  **WSGI Server:** Django's default server is single-threaded. Run the application behind Gunicorn (`gunicorn jwtproject.wsgi:application`) and reverse-proxy it through Nginx.

---

## 13. Troubleshooting & FAQs

**Q: I am getting a `ModuleNotFoundError: No module named 'jwtapp.backends'` when I try to login.**
**Fix:** Ensure that the file `jwtapp/backends.py` exists, is spelled correctly (with an 's' at the end), and contains the `EmailOrMobileBackend` class. Python's module resolution is strict about naming conventions.

**Q: Every login attempt results in "Account locked: too many login attempts."**
**Fix:** Django Axes has triggered its defense mechanism. Open your terminal, ensure the virtual environment is active, and run `python manage.py axes_reset` to flush the lock tracking database.

**Q: The Forgot Password API throws `SMTPAuthenticationError` or `ConnectionRefusedError`.**
**Fix:** Your Gmail configuration is incorrect. Google no longer allows basic password authentication for external apps. You must enable 2-Step Verification on your Google Account, search for "App Passwords", generate a specific 16-character string, and place it in the `EMAIL_HOST_PASSWORD` variable in `settings.py`.

**Q: My frontend is getting CORS policy blocked errors.**
**Fix:** Ensure that `corsheaders` is properly installed in `INSTALLED_APPS`, its middleware is placed *above* the `CommonMiddleware` in the `MIDDLEWARE` array, and that `CORS_ALLOW_ALL_ORIGINS = True` is set for local development testing.

---

## 14. Developer Details

* **Lead Architect:** Sagar Kumar
* **Focus:** Python Backend Technologies, E-Commerce Infrastructure, System Automation.
* **Status:** Continuous Integration & Development phase.

*This documentation reflects a high-standard development lifecycle, optimized for clarity, security, and maintainability.*
