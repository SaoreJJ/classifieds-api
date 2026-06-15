"""
Фильтры для поиска и сортировки объявлений.

Позволяют фильтровать объявления по:
- категории
- диапазону цен (от и до)
- поиску по тексту в заголовке и описании
"""

import django_filters
from .models import Ad


class AdFilter(django_filters.FilterSet):
    """Фильтр объявлений."""

    title = django_filters.CharFilter(
        lookup_expr='icontains',
        help_text='Поиск по заголовку (без учёта регистра)',
    )
    description = django_filters.CharFilter(
        lookup_expr='icontains',
        help_text='Поиск по описанию (без учёта регистра)',
    )
    price_min = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='gte',
        help_text='Минимальная цена',
    )
    price_max = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='lte',
        help_text='Максимальная цена',
    )
    category = django_filters.NumberFilter(
        field_name='category_id',
        help_text='ID категории',
    )

    class Meta:
        model = Ad
        fields = ['title', 'description', 'category', 'status']