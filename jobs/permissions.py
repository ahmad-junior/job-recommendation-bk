from rest_framework import permissions

DANGER_METHODS = ["PUT", "PATCH", "DELETE"]


class IsAdminOrEmployerOrReadOnly(permissions.BasePermission):
    """
    Custom permission:
    - Admin: Can view, update, and delete jobs (no create).
    - Employer: Can manage only their own jobs (full CRUD).
    - Job Seeker: Read-only.
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_admin:
            if request.method in permissions.SAFE_METHODS or request.method in DANGER_METHODS:
                return True
            return False

        if user.is_employer:
            return True

        if user.is_job_seeker:
            return request.method in permissions.SAFE_METHODS

        return False

    def has_object_permission(self, request, view, obj):
        user = request.user

        if user.is_admin:
            if request.method in permissions.SAFE_METHODS or request.method in DANGER_METHODS:
                return True
            return False

        if user.is_employer:
            if request.method in permissions.SAFE_METHODS:
                return True
            return obj.admin == user

        if user.is_job_seeker:
            return request.method in permissions.SAFE_METHODS

        return False
