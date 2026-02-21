from rest_framework.permissions import BasePermission


def _get_role(user):
    if not user or not user.is_authenticated:
        return None
    profile = getattr(user, "profile", None)
    if profile is None:
        return None
    return getattr(profile, "role", None)


class IsAdminOrManager(BasePermission):
    """Allow Django staff/superuser OR profile role in {admin, manager}."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_staff or user.is_superuser:
            return True
        return _get_role(user) in {"admin", "manager"}


class IsAdminOrManagerOrReadOnly(IsAdminOrManager):
    """Read for everyone, write for admin/manager."""

    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return super().has_permission(request, view)
