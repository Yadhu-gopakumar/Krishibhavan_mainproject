from django.contrib import admin
from .models import User,FarmerProfile


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("username", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("username", "email")

    # Only Officer & Superuser can SEE users
    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser or request.user.role == "officer"

    # Only Officer & Superuser can EDIT users
    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser or request.user.role == "officer"

    # Only Superuser can DELETE users (recommended)
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


admin.site.register(FarmerProfile)
