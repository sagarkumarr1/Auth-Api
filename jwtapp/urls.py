from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterView,
    LoginView,
    LogoutView,
    EmailVerifyView,
    ResendVerifyOTPView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
    ChangePasswordView,
    ProfileView,
    GoogleLoginView,
    ProtectedView,
    VendorDashboardView,
    AdminDashboardView,
)

urlpatterns = [

    # --- Auth ---
    path('register/',      RegisterView.as_view(),      name='auth_register'),
    path('login/',         LoginView.as_view(),          name='auth_login'),
    path('logout/',        LogoutView.as_view(),         name='auth_logout'),
    path('token/refresh/', TokenRefreshView.as_view(),   name='token_refresh'),

    # --- Email Verification ---
    path('email/verify/',        EmailVerifyView.as_view(),     name='email_verify'),
    path('email/resend-otp/',    ResendVerifyOTPView.as_view(), name='email_resend_otp'),

    # --- Password Management ---
    path('password/reset/',         PasswordResetRequestView.as_view(), name='password_reset_request'),
    path('password/reset/confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('password/change/',        ChangePasswordView.as_view(),       name='password_change'),

    # --- Profile ---
    path('profile/', ProfileView.as_view(), name='profile'),

    # --- Google Login ---
    path('auth/google/', GoogleLoginView.as_view(), name='google_login'),

    # --- Dashboards (role protected) ---
    path('protected/',        ProtectedView.as_view(),       name='protected'),
    path('vendor/dashboard/', VendorDashboardView.as_view(), name='vendor_dashboard'),
    path('admin/dashboard/',  AdminDashboardView.as_view(),  name='admin_dashboard'),
]
