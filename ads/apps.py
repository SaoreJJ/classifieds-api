"""
Конфигурация приложения ads для Django.

Определяет имя приложения и тип первичного ключа по умолчанию.
"""

from django.apps import AppConfig


class AdsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ads'
    verbose_name = 'Доска объявлений'