from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import generics, status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from django.core.mail import send_mail
from django.conf import settings

from .models import User, OTPVerification
from .serializers import (
    RegisterSerializer,
    MyTokenObtainPairSerializer,
    EmailVerifySerializer,
    ChangePasswordSerializer,
    UserProfileSerializer,
    GoogleLoginSerializer,
)
from .permissions import IsAdminUser, IsVendorUser, IsVendorOrAdmin, IsEmailVerified


# ---------------------------------------------------------------------------
# Helper — tokens 
# ---------------------------------------------------------------------------
def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    refresh['role']      = user.role
    refresh['email']     = user.email
    refresh['full_name'] = user.full_name
    refresh['is_email_verified'] = user.is_email_verified
    return {
        'refresh': str(refresh),
        'access':  str(refresh.access_token),
    }


# ---------------------------------------------------------------------------
# 1. Register
# ---------------------------------------------------------------------------
class RegisterView(generics.CreateAPIView):
    queryset         = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        #Send OTP email
        otp_obj = OTPVerification.objects.filter(
            user=user,
            purpose=OTPVerification.PURPOSE_EMAIL_VERIFY,
            is_used=False
        ).last()

        if otp_obj:
            _send_otp_email(user, otp_obj.otp, purpose='verification')

        return Response({
            "message": "Registration successful! Email pe OTP bheja gaya hai.",
            "email": user.email,
            "role":  user.role,
        }, status=status.HTTP_201_CREATED)


# ---------------------------------------------------------------------------
# 2. Login
# ---------------------------------------------------------------------------
class LoginView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer


# ---------------------------------------------------------------------------
# 3. Logout — refresh token blacklist
# ---------------------------------------------------------------------------
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if not refresh_token:
                return Response(
                    {"error": "refresh token zaroori hai."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(
                {"message": "Logout successful!"},
                status=status.HTTP_205_RESET_CONTENT
            )
        except Exception:
            return Response(
                {"error": "Invalid token ya already logged out."},
                status=status.HTTP_400_BAD_REQUEST
            )


# ---------------------------------------------------------------------------
# 4. Email Verify
# ---------------------------------------------------------------------------
class EmailVerifyView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = EmailVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user    = serializer.validated_data['user']
        otp_obj = serializer.validated_data['otp_obj']

        otp_obj.is_used = True
        otp_obj.save()

        user.is_email_verified = True
        user.save()

        tokens = get_tokens_for_user(user)
        return Response({
            "message": "Email verify ho gaya!",
            **tokens
        }, status=status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# 5. Resend Verification OTP
# ---------------------------------------------------------------------------
class ResendVerifyOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"error": "User nahi mila."}, status=status.HTTP_404_NOT_FOUND)

        if user.is_email_verified:
            return Response({"message": "Email pehle se verify hai."}, status=status.HTTP_200_OK)

        otp_obj = OTPVerification.create_otp(user, OTPVerification.PURPOSE_EMAIL_VERIFY)
        _send_otp_email(user, otp_obj.otp, purpose='verification')

        return Response({"message": "OTP dobara bhej diya gaya."}, status=status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# 6. Password Reset — Request OTP
# ---------------------------------------------------------------------------
class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        # Security: user exist kare ya na kare, same response do
        try:
            user = User.objects.get(email=email)
            otp_obj = OTPVerification.create_otp(user, OTPVerification.PURPOSE_PASSWORD_RESET)
            _send_otp_email(user, otp_obj.otp, purpose='reset')
        except User.DoesNotExist:
            pass

        return Response({
            "message": "Agar email registered hai toh OTP bhej diya gaya hai."
        }, status=status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# 7. Password Reset — Confirm
# ---------------------------------------------------------------------------
class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email        = request.data.get('email')
        otp          = request.data.get('otp')
        new_password = request.data.get('new_password')

        if not all([email, otp, new_password]):
            return Response(
                {"error": "email, otp aur new_password teeno zaroori hain."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"error": "User nahi mila."}, status=status.HTTP_404_NOT_FOUND)

        otp_obj = OTPVerification.objects.filter(
            user=user,
            otp=otp,
            purpose=OTPVerification.PURPOSE_PASSWORD_RESET,
            is_used=False
        ).last()

        if not otp_obj:
            return Response({"error": "OTP galat hai."}, status=status.HTTP_400_BAD_REQUEST)
        if otp_obj.is_expired():
            return Response({"error": "OTP expire ho gaya."}, status=status.HTTP_400_BAD_REQUEST)

        # Password update karo
        user.set_password(new_password)
        user.save()

        otp_obj.is_used = True
        otp_obj.save()

        return Response({"message": "Password reset ho gaya! Ab login karo."}, status=status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# 8. Change Password (logged in user)
# ---------------------------------------------------------------------------
class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data, context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        return Response({"message": "Password change ho gaya!"}, status=status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# 9. Profile — GET / PATCH
# ---------------------------------------------------------------------------
class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)

    def patch(self, request):
        serializer = UserProfileSerializer(
            request.user, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


# ---------------------------------------------------------------------------
# 10. Google Login
# ---------------------------------------------------------------------------
class GoogleLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = GoogleLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        id_token = serializer.validated_data['id_token']

        try:
            google_data = _verify_google_token(id_token)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        google_id = google_data['sub']
        email     = google_data['email']
        full_name = google_data.get('name', '')
        avatar    = google_data.get('picture', '')

        # User dhundo ya banao
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'full_name':        full_name,
                'google_id':        google_id,
                'avatar':           avatar,
                'is_email_verified': True,
                'role':             User.CUSTOMER,
            }
        )
        if not created and not user.google_id:
            user.google_id = google_id
            user.avatar    = avatar
            user.is_email_verified = True
            user.save()

        tokens = get_tokens_for_user(user)
        return Response({
            "message": "Google login successful!",
            "is_new_user": created,
            **tokens
        }, status=status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# Dashboard views (role-protected)
# ---------------------------------------------------------------------------
class ProtectedView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "message": f"Welcome {request.user.full_name}!",
            "role":    request.user.role,
        })


class VendorDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsVendorUser]

    def get(self, request):
        return Response({
            "message":   f"Vendor dashboard — {request.user.shop_name}",
            "shop_name": request.user.shop_name,
        })


class AdminDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        total_users    = User.objects.count()
        total_vendors  = User.objects.filter(role='vendor').count()
        total_customers = User.objects.filter(role='customer').count()
        return Response({
            "message":         "Admin dashboard",
            "total_users":     total_users,
            "total_vendors":   total_vendors,
            "total_customers": total_customers,
        })


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------
def _send_otp_email(user, otp, purpose='verification'):
    if purpose == 'verification':
        subject = "Email Verify karo — OTP"
        body    = (
            f"Hello {user.full_name},\n\n"
            f"Aapka email verification OTP hai:\n\n"
            f"    {otp}\n\n"
            f"Ye OTP 10 minute mein expire ho jayega.\n\n"
            f"Regards,\nTeam"
        )
    else:
        subject = "Password Reset — OTP"
        body    = (
            f"Hello {user.full_name},\n\n"
            f"Aapka password reset OTP hai:\n\n"
            f"    {otp}\n\n"
            f"Ye OTP 10 minute mein expire ho jayega.\n"
            f"Agar aapne request nahi ki toh ignore karo.\n\n"
            f"Regards,\nTeam"
        )
    try:
        send_mail(subject, body, settings.EMAIL_HOST_USER, [user.email], fail_silently=False)
    except Exception as e:
        # Production mein logging use karo
        print(f"[EMAIL ERROR] {e}")


def _verify_google_token(id_token_str):
    """
    Google id_token verify karta hai.
    Requirement: pip install google-auth
    Frontend se Google Sign-In ke baad milne wala id_token yahan pass karo.
    """
    from google.oauth2 import id_token
    from google.auth.transport import requests as google_requests

    CLIENT_ID = settings.GOOGLE_OAUTH2_CLIENT_ID  # settings mein set karo
    id_info = id_token.verify_oauth2_token(
        id_token_str,
        google_requests.Request(),
        CLIENT_ID
    )
    if id_info['iss'] not in ['accounts.google.com', 'https://accounts.google.com']:
        raise ValueError("Invalid Google token issuer.")
    return id_info
