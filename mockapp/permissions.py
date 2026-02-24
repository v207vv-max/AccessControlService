from rest_framework.permissions import BasePermission

from access.services import user_has_access


class CanReadDocuments(BasePermission):
    message = "Forbidden: no access to documents.read"

    def has_permission(self, request, view):
        return user_has_access(request.user, resource_code="documents", action_code="read")


class CanReadReports(BasePermission):
    message = "Forbidden: no access to reports.read"

    def has_permission(self, request, view):
        return user_has_access(request.user, resource_code="reports", action_code="read")
