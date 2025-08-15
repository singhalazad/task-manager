from rest_framework import permissions

class IsOwnerOrAdminForUnsafe(permissions.BasePermission):
    """
    SAFE methods: anyone can read.
    UNSAFE methods: only owner or admin can modify.
    """

    def has_permission(self, request, view):
        # Allow anyone to read
        if request.method in permissions.SAFE_METHODS:
            return True
        # For write actions, must be authenticated
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        # Read permissions: always allow
        if request.method in permissions.SAFE_METHODS:
            return True
        # Write permissions: only owner or admin
        return (
            request.user.is_authenticated
            and (obj.owner_id == request.user.id or getattr(request.user, "is_admin", False))
        )
