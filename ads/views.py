"""
Представления (ViewSets) — основная бизнес-логика API.

Содержит:
- Регистрацию пользователя
- CRUD для категорий (только для админов)
- CRUD для объявлений (с фильтрацией, поиском и сортировкой)
- CRUD для комментариев (привязанных к конкретному объявлению)
"""

from rest_framework import viewsets, permissions, generics, filters
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django.contrib.auth import get_user_model
from django_filters.rest_framework import DjangoFilterBackend

from .models import Ad, Comment, Category
from .serializers import (
    AdListSerializer,
    AdDetailSerializer,
    CommentSerializer,
    CategorySerializer,
    UserSerializer,
)
from .permissions import IsAuthorOrReadOnly, IsAuthorOrAdmin
from .filters import AdFilter

User = get_user_model()


class UserRegisterView(generics.CreateAPIView):
    """
    Регистрация нового пользователя.

    Доступна без аутентификации.
    POST /api/v1/auth/register/
    """

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]


class CategoryViewSet(viewsets.ModelViewSet):
    """
    Управление категориями.

    Доступно только администраторам.
    GET — список, POST — создать, PUT/PATCH — изменить, DELETE — удалить.
    """

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]


class AdViewSet(viewsets.ModelViewSet):
    """
    Объявления.

    Поддерживает:
    - поиск по тексту (параметр ?search=)
    - фильтрацию по цене, категории, статусу
    - сортировку по цене и дате (параметр ?ordering=price или ?ordering=-created_at)
    """

    queryset = Ad.objects.filter(status='active').select_related(
        'author', 'category'
    ).prefetch_related('comments')
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = AdFilter
    search_fields = ['title', 'description']
    ordering_fields = ['price', 'created_at']

    def get_serializer_class(self):
        """Для списка — облегчённый сериализатор, для деталей — полный."""
        if self.action == 'list':
            return AdListSerializer
        return AdDetailSerializer

    def perform_create(self, serializer):
        """Подставляет текущего пользователя как автора."""
        serializer.save(author=self.request.user)


class CommentViewSet(viewsets.ModelViewSet):
    """
    Комментарии к объявлению.

    Привязаны к конкретному объявлению через ad_pk в URL.
    GET  /ads/{ad_pk}/comments/       — список
    POST /ads/{ad_pk}/comments/       — создать
    GET  /ads/{ad_pk}/comments/{id}/  — детали
    PUT/PATCH/DELETE — только автор или админ.
    """

    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrAdmin]

    def get_queryset(self):
        """Фильтрует комментарии по объявлению из URL."""
        return Comment.objects.filter(ad_id=self.kwargs['ad_pk'])

    def perform_create(self, serializer):
        """Подставляет объявление из URL и текущего пользователя."""
        ad = Ad.objects.get(pk=self.kwargs['ad_pk'])
        serializer.save(author=self.request.user, ad=ad)