from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin
from .models import User, Facility, Claim, ClaimDocument, ClaimHistory, Notification


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    ordering = ("email",)
    list_display = (
        "email", "first_name", "last_name", "role",
        "officer_approval_status", "facility", "is_active", "is_staff",
    )
    list_filter = ("role", "officer_approval_status", "is_active")
    search_fields = ("email", "first_name", "last_name")
    actions = ("approve_officer_registrations", "reject_officer_registrations")

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal information", {"fields": (
            "first_name", "last_name", "phone", "role",
            "facility", "officer_approval_status",
        )}),
        ("Permissions", {"fields": (
            "is_active", "is_staff", "is_superuser", "groups", "user_permissions",
        )}),
        ("Dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": (
            "email", "first_name", "last_name", "password1", "password2",
            "role", "facility",
        )}),
    )
    filter_horizontal = ("groups", "user_permissions")

    def _is_project_admin(self, request):
        return request.user.is_superuser and request.user.role == "admin"

    def has_module_permission(self, request):
        return self._is_project_admin(request)

    def has_view_permission(self, request, obj=None):
        return self._is_project_admin(request)

    def has_add_permission(self, request):
        return self._is_project_admin(request)

    def has_change_permission(self, request, obj=None):
        return self._is_project_admin(request)

    def has_delete_permission(self, request, obj=None):
        return self._is_project_admin(request)

    @admin.action(description="Approve selected insurance officer registrations")
    def approve_officer_registrations(self, request, queryset):
        updated = queryset.filter(role="officer").update(
            officer_approval_status="approved", is_active=True,
        )
        self.message_user(
            request, f"{updated} insurance officer registration(s) approved.",
            messages.SUCCESS,
        )

    @admin.action(description="Reject selected insurance officer registrations")
    def reject_officer_registrations(self, request, queryset):
        updated = queryset.filter(role="officer").update(
            officer_approval_status="rejected", is_active=False,
        )
        self.message_user(
            request, f"{updated} insurance officer registration(s) rejected.",
            messages.WARNING,
        )


admin.site.register([Facility, Claim, ClaimDocument, ClaimHistory, Notification])
