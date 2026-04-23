from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, OTPVerification


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display  = ('email', 'full_name', 'role', 'is_email_verified', 'is_active', 'created_at')
    list_filter   = ('role', 'is_active', 'is_email_verified', 'is_vendor_approved')
    search_fields = ('email', 'full_name', 'mobile')
    ordering      = ('-created_at',)

    fieldsets = (
        ('Login Info',  {'fields': ('email', 'password')}),
        ('Personal',    {'fields': ('full_name', 'mobile', 'avatar')}),
        ('Role & Status', {'fields': ('role', 'is_email_verified', 'is_active', 'is_staff')}),
        ('Vendor Info', {'fields': ('shop_name', 'shop_description', 'is_vendor_approved')}),
        ('Social',      {'fields': ('google_id',)}),
        ('Permissions', {'fields': ('is_superuser', 'groups', 'user_permissions')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields':  ('email', 'full_name', 'role', 'password1', 'password2'),
        }),
    )

    # Vendor approve/disapprove action
    actions = ['approve_vendors', 'disapprove_vendors']

    def approve_vendors(self, request, queryset):
        queryset.filter(role='vendor').update(is_vendor_approved=True)
        self.message_user(request, "Selected vendors approved!")
    approve_vendors.short_description = "Selected vendors ko approve karo"

    def disapprove_vendors(self, request, queryset):
        queryset.filter(role='vendor').update(is_vendor_approved=False)
        self.message_user(request, "Selected vendors disapproved!")
    disapprove_vendors.short_description = "Selected vendors ko disapprove karo"


@admin.register(OTPVerification)
class OTPVerificationAdmin(admin.ModelAdmin):
    list_display  = ('user', 'purpose', 'is_used', 'created_at', 'expires_at')
    list_filter   = ('purpose', 'is_used')
    search_fields = ('user__email',)
    readonly_fields = ('created_at',)
