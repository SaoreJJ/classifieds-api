"""
Пользовательские права доступа для API.

Определяют, кто может просматривать, редактировать и удалять ресурсы:
- IsAuthorOrReadOnly  — для объявлений (редактирует только автор)
- IsAuthorOrAdmin     — для комментариев (удаляет автор или админ)
"""

from rest_framework import permissions


class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    Разрешает чтение всем пользователям.
    Изменение и удаление — только автору объекта.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author == request.user


class IsAuthorOrAdmin(permissions.BasePermission):
    """
    Разрешает чтение всем.
    Изменение и удаление — автору комментария или администратору.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author == request.user or request.user.is_staff