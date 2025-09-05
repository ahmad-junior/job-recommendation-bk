from rest_framework import permissions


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
