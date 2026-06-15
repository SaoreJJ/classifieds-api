"""
URL-маршруты приложения ads.

Включает:
- Роутер для объявлений и категорий (автоматический CRUD)
- Эндпоинты аутентификации (регистрация, вход, обновление токена)
- Вложенные маршруты комментариев (привязаны к конкретному объявлению)
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import AdViewSet, CommentViewSet, CategoryViewSet, UserRegisterView

router = DefaultRouter()
router.register(r'ads', AdViewSet, basename='ad')
router.register(r'categories', CategoryViewSet, basename='category')

urlpatterns = [
    # Аутентификация
    path('auth/register/', UserRegisterView.as_view(), name='register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # CRUD объявлений и категорий
    path('', include(router.urls)),

    # Комментарии к объявлению
    path(
        'ads/<int:ad_pk>/comments/',
        CommentViewSet.as_view({'get': 'list', 'post': 'create'}),
        name='ad-comments-list',
    ),
    path(
        'ads/<int:ad_pk>/comments/<int:pk>/',
        CommentViewSet.as_view({
            'get': 'retrieve',
            'put': 'update',
            'patch': 'partial_update',
            'delete': 'destroy',
        }),
        name='ad-comments-detail',
    ),
]