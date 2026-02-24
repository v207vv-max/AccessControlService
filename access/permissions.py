from rest_framework.permissions import BasePermission

from .services import user_has_admin_role


class IsAccessAdmin(BasePermission):
    message = "Admin role required"

    def has_permission(self, request, view):
        return user_has_admin_role(request.user)
