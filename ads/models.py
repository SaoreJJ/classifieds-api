"""
Модели базы данных для доски объявлений.

Содержит три основные сущности:
- Category  — категории объявлений (Авто, Недвижимость, Услуги...)
- Ad        — сами объявления с ценой, описанием, статусом
- Comment   — комментарии пользователей к объявлениям
"""

from django.conf import settings
from django.db import models


class Category(models.Model):
    """Категория объявления."""

    name = models.CharField(
        verbose_name='Название',
        max_length=100,
        unique=True,
        help_text='Уникальное имя категории (например, "Авто", "Недвижимость")',
    )

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name


class Ad(models.Model):
    """Объявление пользователя."""

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Активно'
        INACTIVE = 'inactive', 'Неактивно'

    title = models.CharField(
        verbose_name='Заголовок',
        max_length=200,
        help_text='Краткий заголовок объявления',
    )
    description = models.TextField(
        verbose_name='Описание',
        help_text='Полное описание товара или услуги',
    )
    price = models.DecimalField(
        verbose_name='Цена',
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Цена в рублях. Оставьте пустым, если цена не указана',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name='ads',
        verbose_name='Категория',
        help_text='Выберите категорию из списка',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ads',
        verbose_name='Автор',
        help_text='Пользователь, создавший объявление',
    )
    image = models.ImageField(
        verbose_name='Изображение',
        upload_to='ads/',
        null=True,
        blank=True,
        help_text='Фотография товара (необязательно)',
    )
    status = models.CharField(
        verbose_name='Статус',
        max_length=10,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text='Активно — видно всем, Неактивно — скрыто',
    )
    created_at = models.DateTimeField(
        verbose_name='Дата создания',
        auto_now_add=True,
    )
    updated_at = models.DateTimeField(
        verbose_name='Дата обновления',
        auto_now=True,
    )

    class Meta:
        verbose_name = 'Объявление'
        verbose_name_plural = 'Объявления'
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Comment(models.Model):
    """Комментарий к объявлению."""

    ad = models.ForeignKey(
        Ad,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Объявление',
        help_text='Объявление, к которому оставлен комментарий',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Автор',
        help_text='Пользователь, оставивший комментарий',
    )
    text = models.TextField(
        verbose_name='Текст',
        help_text='Текст комментария',
    )
    created_at = models.DateTimeField(
        verbose_name='Дата создания',
        auto_now_add=True,
    )

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ['created_at']

    def __str__(self):
        return f'Комментарий от {self.author} к "{self.ad}"'