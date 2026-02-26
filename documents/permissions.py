from rest_framework.permissions import BasePermission, SAFE_METHODS
from users.models import User
from .models import DocumentPermission


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        u = request.user
        return bool(u and getattr(u, "is_authenticated", False) and u.role == User.ROLE_ADMIN)


class DocumentAccessPermission(BasePermission):
    """
    Owner: полный доступ
    Admin: полный доступ
    ACL: по флагам
    """

    def has_object_permission(self, request, view, obj):
        user = request.user

        # DRF уже отрежет неавторизованных через IsAuthenticated,
        # но оставим на всякий случай
        if not user or not getattr(user, "is_authenticated", False):
            return False

        # admin
        if getattr(user, "role", None) == User.ROLE_ADMIN:
            return True

        # owner
        if obj.owner_id == user.id:
            return True

        perm = DocumentPermission.objects.filter(document=obj, user=user).first()
        if not perm:
            return False

        if request.method in SAFE_METHODS:  # GET/HEAD/OPTIONS
            return perm.can_read

        if request.method in ("PUT", "PATCH"):
            return perm.can_update

        if request.method == "DELETE":
            return perm.can_delete

        return False
