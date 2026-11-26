"""Permisos personalizados del Caso 1."""
from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """Lectura libre; escritura solo admin/bibliotecario."""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.is_staff


class IsOwnerOrAdmin(permissions.BasePermission):
    """Solo el dueño del recurso o un admin."""
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        return getattr(obj, 'usuario_id', None) == request.user.id


class PuedeCrearPrestamo(permissions.BasePermission):
    message = "Solo bibliotecarios o admin pueden crear préstamos."

    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_staff
            or getattr(request.user, 'tipo', '') in ('docente', 'admin')
        )