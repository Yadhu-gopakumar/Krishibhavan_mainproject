from django.contrib import admin
from .models import User, FarmerProfile


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("username", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("username", "email")

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)

        # Hide admin-level fields for farmers
        if obj and obj.role == "farmer":
            for field in ["is_staff", "is_superuser", "groups", "user_permissions"]:
                if field in form.base_fields:
                    form.base_fields.pop(field)

        return form

    # Permissions
    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser or request.user.role == "officer"

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser or request.user.role == "officer"

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
@admin.register(FarmerProfile)
class FarmerProfileAdmin(admin.ModelAdmin):
    list_display = (
        "farmer_name",
        "phone",
        "address",
        "house_number",
        "land_area",
        "caste",
        "age",
    )

    search_fields = (
        "phone",
        "user__first_name",
        "user__last_name",
        "user__email",
    )

    list_filter = (
        "caste",
        "age",
    )

    ordering = ("user__first_name",)

    list_per_page = 20   # ✅ pagination: 20 records per page

    # ✅ Show First Name + Last Name instead of username
    def farmer_name(self, obj):
        first = obj.user.first_name or ""
        last = obj.user.last_name or ""
        full_name = f"{first} {last}".strip()
        return full_name if full_name else obj.user.username

    farmer_name.short_description = "Farmer Name"
    farmer_name.admin_order_field = "user__first_name"
