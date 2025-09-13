from rest_framework import permissions

DANGER_METHODS = ["PUT", "PATCH", "DELETE"]
SAFE_AND_WRITE_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE"]


class IsAdminReadOnly(permissions.BasePermission):
    """
    Custom permission for logs:
    - Only Admin users are allowed to read logs (GET, HEAD, OPTIONS).
    - No user (including Admins) can create, update, or delete logs.
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated or not user.is_admin:
            return False

        return request.method in permissions.SAFE_METHODS

    def has_object_permission(self, request, view, obj):
        return self.has_permission(request, view)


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


class IsSelfOrAdmin(permissions.BasePermission):
    """
    Custom permission for User model:
    - Admin: Can view, update, and delete any user.
    - Self: Can view and update only their own profile (no delete).
    - Others: No access.
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_admin:
            return True

        if request.method in permissions.SAFE_METHODS or request.method in ["PUT", "PATCH"]:
            return True

        return False

    def has_object_permission(self, request, view, obj):
        user = request.user

        if user.is_admin:
            return True

        if obj == user:
            if request.method in permissions.SAFE_METHODS or request.method in ["PUT", "PATCH"]:
                return True
            return False

        return False


class IsSelfOnly(permissions.BasePermission):
    """
    Custom permission:
    - Only the authenticated user (self) can view, update, or delete their profile.
    - Admins do NOT get special access here.
    - No one else has permission.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return obj == request.user and request.method in SAFE_AND_WRITE_METHODS


class IsSelfAndJobSeekerOnly(permissions.BasePermission):
    """
    Custom permission:
    - Only the authenticated job seeker user (self) can view, update, or delete their profile.
    - Admins or Employers do NOT get special access here.
    - No one else has permission.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_job_seeker

    def has_object_permission(self, request, view, obj):
        return (
            obj.user == request.user
            and request.user.is_job_seeker
            and request.method in SAFE_AND_WRITE_METHODS
        )


class IsSelfNotificationOnly(permissions.BasePermission):
    """
    Permission for Notification:
    - Only the owner of the notification can view, update (mark read), or delete.
    - Admins do NOT get special access.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return obj.user == request.user and request.method in SAFE_AND_WRITE_METHODS
