import re
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import authenticate
from .models import User, OTPVerification


# ---------------------------------------------------------------------------
# 1. JWT Token — payload mein extra data inject karo
# ---------------------------------------------------------------------------
class MyTokenObtainPairSerializer(TokenObtainPairSerializer):

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # JWT payload mein ye claims add honge
        token['role']      = user.role
        token['email']     = user.email
        token['full_name'] = user.full_name
        token['is_email_verified'] = user.is_email_verified
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        # Login response mein bhi ye data milega
        data['role']      = self.user.role
        data['email']     = self.user.email
        data['full_name'] = self.user.full_name
        data['is_email_verified'] = self.user.is_email_verified
        # Vendor ko extra info
        if self.user.is_vendor:
            data['is_vendor_approved'] = self.user.is_vendor_approved
            data['shop_name']          = self.user.shop_name
        return data


# ---------------------------------------------------------------------------
# 2. Register Serializer — Customer default, Vendor optional
# ---------------------------------------------------------------------------
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password]
    )
    # Optional vendor fields
    shop_name        = serializers.CharField(required=False, allow_blank=True)
    shop_description = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model  = User
        fields = (
            'full_name', 'email', 'mobile', 'password',
            'role', 'shop_name', 'shop_description'
        )
        extra_kwargs = {
            'role': {'required': False},
        }

    def validate_mobile(self, value):
        if value and not re.match(r'^\d{10,15}$', value):
            raise serializers.ValidationError(
                "Mobile number sirf digits hone chahiye (10-15 digits)."
            )
        return value

    def validate_role(self, value):
        # Sirf customer ya vendor allowed — admin direct nahi ban sakta
        if value not in [User.CUSTOMER, User.VENDOR]:
            raise serializers.ValidationError(
                "Registration ke waqt sirf 'customer' ya 'vendor' role allowed hai."
            )
        return value

    def validate(self, attrs):
        # Agar vendor ban raha hai toh shop_name zaroori hai
        role = attrs.get('role', User.CUSTOMER)
        if role == User.VENDOR and not attrs.get('shop_name'):
            raise serializers.ValidationError(
                {"shop_name": "Vendor registration ke liye shop_name zaroori hai."}
            )
        return attrs

    def create(self, validated_data):
        role             = validated_data.pop('role', User.CUSTOMER)
        shop_name        = validated_data.pop('shop_name', None)
        shop_description = validated_data.pop('shop_description', None)

        user = User.objects.create_user(role=role, **validated_data)

        if role == User.VENDOR:
            user.shop_name        = shop_name
            user.shop_description = shop_description
            user.save()

        # Email verification OTP generate 
        OTPVerification.create_otp(user, OTPVerification.PURPOSE_EMAIL_VERIFY)
        return user


# ---------------------------------------------------------------------------
# 3. Email Verify Serializer
# ---------------------------------------------------------------------------
class EmailVerifySerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp   = serializers.CharField(max_length=6)

    def validate(self, attrs):
        email = attrs['email']
        otp   = attrs['otp']

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("User nahi mila.")

        otp_obj = OTPVerification.objects.filter(
            user=user,
            otp=otp,
            purpose=OTPVerification.PURPOSE_EMAIL_VERIFY,
            is_used=False
        ).last()

        if not otp_obj:
            raise serializers.ValidationError("OTP galat hai.")
        if otp_obj.is_expired():
            raise serializers.ValidationError("OTP expire ho gaya. Dobara request karo.")

        attrs['user']    = user
        attrs['otp_obj'] = otp_obj
        return attrs


# ---------------------------------------------------------------------------
# 4. Change Password Serializer
# ---------------------------------------------------------------------------
class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Purana password galat hai.")
        return value


# ---------------------------------------------------------------------------
# 5. User Profile Serializer
# ---------------------------------------------------------------------------
class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model  = User
        fields = (
            'id', 'email', 'mobile', 'full_name', 'role',
            'avatar', 'is_email_verified', 'created_at',
            'shop_name', 'shop_description', 'is_vendor_approved'
        )
        read_only_fields = (
            'id', 'email', 'role', 'is_email_verified',
            'created_at', 'is_vendor_approved'
        )


# ---------------------------------------------------------------------------
# 6. Google Login Serializer
# ---------------------------------------------------------------------------
class GoogleLoginSerializer(serializers.Serializer):
    id_token = serializers.CharField()
