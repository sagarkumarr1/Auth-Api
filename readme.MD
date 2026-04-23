# 🔐 JWT Auth — E-Commerce Grade Authentication System

A production-ready, plug-and-play JWT authentication backend built with **Django** and **Django REST Framework**. Supports **Customer**, **Vendor**, and **Admin** roles with email/mobile login, OTP-based email verification, password reset, and Google OAuth2 login — ready to drop into any e-commerce project.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🔑 Dual Login | Email **or** Mobile number se login |
| 👥 Role System | Customer · Vendor · Admin |
| 📧 Email Verification | OTP (10 min expiry) |
| 🔄 JWT Tokens | Access (15 min) + Refresh (7 days), rotating & blacklisted on logout |
| 🔒 Password Reset | OTP-based, no long URLs |
| 🛡️ Brute Force Protection | Django Axes — 5 attempts ke baad IP lock |
| 🌐 Google Login | OAuth2 id_token verify |
| 🏪 Vendor System | Shop info + Admin approval flow |
| 📖 API Docs | Auto-generated Swagger UI at `/api/docs/` |
| 🔐 Secure Config | All secrets `.env` mein — hardcoded kuch nahi |

---

## 🛠️ Tech Stack

- **Python** 3.10+
- **Django** 4.2+
- **Django REST Framework** 3.15+
- **djangorestframework-simplejwt** — JWT tokens
- **django-axes** — Brute force protection
- **django-cors-headers** — CORS handling
- **drf-spectacular** — Swagger API docs
- **google-auth** — Google OAuth2 verification
- **python-dotenv** — Environment variables

---

## 📁 Project Structure

```
jwt-auth/
├── manage.py
├── requirements.txt
├── .env.example              ← copy karke .env banao
├── .gitignore
│
├── jwtproject/               ← Django project config
│   ├── settings.py           ← env-based, secure settings
│   └── urls.py               ← root URLs + Swagger
│
└── jwtapp/                   ← Main auth app
    ├── models.py             ← User (UUID PK) + OTPVerification
    ├── serializers.py        ← Register, Login, Verify, Profile
    ├── views.py              ← All API logic
    ├── urls.py               ← All endpoints
    ├── permissions.py        ← IsAdminUser, IsVendorUser, etc.
    ├── backends.py           ← Email/Mobile dual login
    ├── admin.py              ← Django admin with vendor approval
    └── utils.py              ← Custom exception handler
```

---

## ⚙️ Setup

### 1. Clone & Virtual Environment

```bash
git clone https://github.com/yourusername/jwt-auth.git
cd jwt-auth

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Variables

```bash
cp .env.example .env
```

`.env` file mein ye fill karo:

```env
SECRET_KEY=your-super-secret-key
DEBUG=True
EMAIL_HOST_USER=your@gmail.com
EMAIL_HOST_PASSWORD=your-16-digit-app-password
GOOGLE_OAUTH2_CLIENT_ID=your-client-id.apps.googleusercontent.com
```

> **Gmail App Password kaise banaye?**
> Google Account → Security → 2-Step Verification ON → App Passwords → Generate 16-digit password.

### 4. Migrate & Run

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Swagger UI: **http://127.0.0.1:8000/api/docs/**

---

## 📡 API Endpoints

### Auth

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `POST` | `/api/register/` | Register (customer/vendor) | ❌ |
| `POST` | `/api/login/` | Login — email ya mobile | ❌ |
| `POST` | `/api/logout/` | Logout + token blacklist | ✅ |
| `POST` | `/api/token/refresh/` | Access token refresh | ❌ |
| `POST` | `/api/auth/google/` | Google OAuth2 login | ❌ |

### Email Verification

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `POST` | `/api/email/verify/` | OTP se verify karo | ❌ |
| `POST` | `/api/email/resend-otp/` | OTP dobara bhejo | ❌ |

### Password Management

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `POST` | `/api/password/reset/` | OTP request karo | ❌ |
| `POST` | `/api/password/reset/confirm/` | OTP + new password | ❌ |
| `POST` | `/api/password/change/` | Old password se change | ✅ |

### Profile & Dashboards

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET/PATCH` | `/api/profile/` | Profile dekho/update karo | ✅ |
| `GET` | `/api/protected/` | Any logged-in user | ✅ |
| `GET` | `/api/vendor/dashboard/` | Approved Vendor only | ✅ Vendor |
| `GET` | `/api/admin/dashboard/` | Admin only | ✅ Admin |

---

## 📬 Request / Response Examples

### Register — Customer

```http
POST /api/register/
Content-Type: application/json

{
    "full_name": "Sagar Kumar",
    "email": "sagar@example.com",
    "mobile": "9876543210",
    "password": "StrongPass@123",
    "role": "customer"
}
```

```json
{
    "message": "Registration successful! Email pe OTP bheja gaya hai.",
    "email": "sagar@example.com",
    "role": "customer"
}
```

### Register — Vendor

```http
POST /api/register/
Content-Type: application/json

{
    "full_name": "Rahul Sharma",
    "email": "rahul@shop.com",
    "password": "StrongPass@123",
    "role": "vendor",
    "shop_name": "Rahul Electronics",
    "shop_description": "Best electronics shop in town"
}
```

### Login

```http
POST /api/login/
Content-Type: application/json

{
    "email": "sagar@example.com",
    "password": "StrongPass@123"
}
```

```json
{
    "access": "eyJ0eXAiOiJKV1QiLCJhbGci...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGci...",
    "role": "customer",
    "email": "sagar@example.com",
    "full_name": "Sagar Kumar",
    "is_email_verified": false
}
```

> Mobile se bhi login kar sakte ho: `"email": "9876543210"`

### Email Verify

```http
POST /api/email/verify/
Content-Type: application/json

{
    "email": "sagar@example.com",
    "otp": "483920"
}
```

### Google Login

```http
POST /api/auth/google/
Content-Type: application/json

{
    "id_token": "Google-frontend-se-mila-id_token"
}
```

---

## 👥 Role System

```
Admin
  └── Sab kuch access
  └── Vendor approve/disapprove kar sakta hai
  └── /api/admin/dashboard/

Vendor (approved)
  └── /api/vendor/dashboard/
  └── Apna shop manage kar sakta hai

Customer
  └── /api/protected/ (any logged-in user)
  └── Apna profile dekh/update kar sakta hai
```

### Permission Classes (apne views mein use karo)

```python
from jwtapp.permissions import (
    IsAdminUser,      # sirf admin
    IsVendorUser,     # sirf approved vendor
    IsVendorOrAdmin,  # vendor ya admin dono
    IsCustomerUser,   # sirf customer
    IsEmailVerified,  # sirf verified email
)

# Example
class MyView(APIView):
    permission_classes = [IsAuthenticated, IsVendorUser]
```

---

## 🛡️ Security

| Feature | Config |
|---|---|
| Brute Force | 5 failed attempts → IP + account lock (1 hr) |
| JWT Blacklist | Logout pe refresh token invalid ho jaata hai |
| OTP Expiry | 10 minutes |
| UUID Primary Key | Integer IDs expose nahi hote |
| .env secrets | SECRET_KEY, email credentials kabhi code mein nahi |
| CORS | Development mein open, production mein restricted |

**Brute force lock reset karna ho toh:**
```bash
python manage.py axes_reset
```

---

## 🚀 Production Checklist

- [ ] `.env` mein `DEBUG=False`
- [ ] `ALLOWED_HOSTS` mein apna domain add karo
- [ ] `CORS_ALLOWED_ORIGINS` mein sirf frontend domain
- [ ] SQLite se **PostgreSQL** migrate karo
- [ ] **Gunicorn** + **Nginx** setup karo
- [ ] `python manage.py collectstatic` run karo
- [ ] HTTPS enforce karo

---

## 🧑‍💻 Developer

**Sagar Kumar**
Python Backend · E-Commerce Infrastructure · Django REST Framework

---

> ⭐ Agar helpful laga toh GitHub pe star do!