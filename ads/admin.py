"""
Регистрация моделей в админ-панели Django.

Позволяет управлять категориями, объявлениями и комментариями
через встроенный интерфейс администратора.
"""

from django.contrib import admin
from .models import Category, Ad, Comment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'author', 'category', 'price', 'status', 'created_at')
    list_filter = ('status', 'category', 'created_at')
    search_fields = ('title', 'description')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('id', 'ad', 'author', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('text',)