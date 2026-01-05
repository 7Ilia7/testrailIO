from rest_framework import permissions

from .models import ProjectMembership


def get_membership_role(user, project_id):
    # Определяем роль пользователя в проекте (суперпользователь = ADMIN).
    if user.is_superuser:
        return ProjectMembership.Role.ADMIN
    membership = ProjectMembership.objects.filter(
        user=user, project_id=project_id, is_active=True
    ).first()
    return membership.role if membership else None


class ProjectWritePermission(permissions.BasePermission):
    # Запрещает запись VIEWER'ам, чтение разрешено всем авторизованным.
    message = "You do not have permission to modify this resource."

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        if view.kwargs.get("pk"):
            return True
        project_id = None
        if hasattr(view, "get_project_id_for_write"):
            project_id = view.get_project_id_for_write(request)
        if project_id is None:
            return False
        role = get_membership_role(request.user, project_id)
        if role is None:
            return False
        return role != ProjectMembership.Role.VIEWER


class AdminOnlyPermission(permissions.BasePermission):
    # Ограничение для глобальных действий (создание/удаление проектов).
    message = "Admin role required."

    def has_permission(self, request, view):
        if request.user.is_superuser:
            return True
        return getattr(request.user, "role", None) == ProjectMembership.Role.ADMIN

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if hasattr(view, "get_project_id_from_object"):
            project_id = view.get_project_id_from_object(obj)
        else:
            project_id = None
        if project_id is None:
            return False
        role = get_membership_role(request.user, project_id)
        if role is None:
            return False
        return role != ProjectMembership.Role.VIEWER
