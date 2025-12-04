from rest_framework import permissions

class IsVerifiedHR(permissions.BasePermission):
    """
    Custom permission:
    - Safe Methods (GET, HEAD, OPTIONS) are allowed for Authenticated Users (Candidates & HR).
    - Write Methods (POST, PUT, DELETE) are only allowed for Verified HR.
    """
    def has_permission(self, request, view):
        # Allow read-only access to any authenticated user
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated

        # Write permissions are only allowed to verified HR users
        return (request.user and
                request.user.is_authenticated and
                request.user.is_hr and
                request.user.is_verified_hr)

class IsCandidate(permissions.BasePermission):
    """
    Only candidates can apply.
    """
    def has_permission(self, request, view):
        return (request.user and
                request.user.is_authenticated and
                request.user.is_candidate)