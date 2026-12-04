from rest_framework.permissions import BasePermission


class IsAdminOrTechnician(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and (
                request.user.is_superuser
                or request.user.role in ['ADMIN', 'TECHNICIAN']
            )
        )


class IsAdminOrAuditor(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and (
                request.user.is_superuser
                or request.user.role in ['ADMIN', 'AUDITOR']
            )
        )