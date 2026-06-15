"""
Тесты для API доски объявлений.

Покрывают:
- Регистрацию пользователя
- Получение JWT-токена
- CRUD объявлений
- Фильтрацию и поиск
- Права доступа (чужие объявления редактировать нельзя)
- Комментарии
"""

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from .models import Category, Ad

User = get_user_model()


class AuthTests(TestCase):
    """Тесты аутентификации."""

    def setUp(self):
        self.client = APIClient()
        self.register_url = '/api/v1/auth/register/'
        self.login_url = '/api/v1/auth/login/'

    def test_register_user(self):
        """Успешная регистрация нового пользователя."""
        response = self.client.post(self.register_url, {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)

    def test_register_short_password(self):
        """Пароль короче 6 символов — ошибка."""
        response = self.client.post(self.register_url, {
            'username': 'testuser',
            'password': '12345',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_user(self):
        """Успешный вход и получение JWT-токенов."""
        User.objects.create_user(username='testuser', password='testpass123')
        response = self.client.post(self.login_url, {
            'username': 'testuser',
            'password': 'testpass123',
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)


class AdTests(TestCase):
    """Тесты CRUD объявлений."""

    def setUp(self):
        self.client = APIClient()
        self.user1 = User.objects.create_user(username='user1', password='pass123')
        self.user2 = User.objects.create_user(username='user2', password='pass123')
        self.category = Category.objects.create(name='Авто')

        response = self.client.post('/api/v1/auth/login/', {
            'username': 'user1',
            'password': 'pass123',
        })
        self.token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')

    def test_create_ad(self):
        """Создание объявления."""
        response = self.client.post('/api/v1/ads/', {
            'title': 'Продам авто',
            'description': 'В хорошем состоянии',
            'price': '500000.00',
            'category_id': self.category.id,
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Ad.objects.count(), 1)
        self.assertEqual(Ad.objects.first().author, self.user1)

    def test_create_ad_unauthorized(self):
        """Создание без токена — ошибка 401."""
        self.client.credentials()
        response = self.client.post('/api/v1/ads/', {
            'title': 'Продам авто',
            'description': 'Тест',
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_ads(self):
        """Получение списка активных объявлений."""
        Ad.objects.create(
            title='Активное', description='Тест', author=self.user1,
            category=self.category, status='active',
        )
        Ad.objects.create(
            title='Неактивное', description='Тест', author=self.user1,
            category=self.category, status='inactive',
        )
        response = self.client.get('/api/v1/ads/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_update_own_ad(self):
        """Автор может редактировать своё объявление."""
        ad = Ad.objects.create(
            title='Старый', description='Тест', author=self.user1,
            category=self.category,
        )
        response = self.client.patch(f'/api/v1/ads/{ad.id}/', {
            'title': 'Новый заголовок',
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ad.refresh_from_db()
        self.assertEqual(ad.title, 'Новый заголовок')

    def test_update_other_ad(self):
        """Чужое объявление редактировать нельзя."""
        ad = Ad.objects.create(
            title='Чужое', description='Тест', author=self.user2,
            category=self.category,
        )
        response = self.client.patch(f'/api/v1/ads/{ad.id}/', {
            'title': 'Взлом',
        })
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_own_ad(self):
        """Автор может удалить своё объявление."""
        ad = Ad.objects.create(
            title='Удалить', description='Тест', author=self.user1,
            category=self.category,
        )
        response = self.client.delete(f'/api/v1/ads/{ad.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Ad.objects.count(), 0)

    def test_filter_by_price(self):
        """Фильтрация по диапазону цен."""
        Ad.objects.create(
            title='Дешёвое', description='Тест', price=100,
            author=self.user1, category=self.category,
        )
        Ad.objects.create(
            title='Дорогое', description='Тест', price=1000,
            author=self.user1, category=self.category,
        )
        response = self.client.get('/api/v1/ads/?price_min=500&price_max=2000')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Дорогое')

    def test_search_by_title(self):
        """Поиск по тексту в заголовке."""
        Ad.objects.create(
            title='Велосипед', description='Тест',
            author=self.user1, category=self.category,
        )
        Ad.objects.create(
            title='Самокат', description='Тест',
            author=self.user1, category=self.category,
        )
        response = self.client.get('/api/v1/ads/?search=вело')
        self.assertEqual(len(response.data), 1)


class CommentTests(TestCase):
    """Тесты комментариев."""

    def setUp(self):
        self.client = APIClient()
        self.user1 = User.objects.create_user(username='user1', password='pass123')
        self.user2 = User.objects.create_user(username='user2', password='pass123')
        self.category = Category.objects.create(name='Услуги')
        self.ad = Ad.objects.create(
            title='Объявление', description='Тест',
            author=self.user1, category=self.category,
        )

        response = self.client.post('/api/v1/auth/login/', {
            'username': 'user1',
            'password': 'pass123',
        })
        self.token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')

    def test_create_comment(self):
        """Создание комментария к объявлению."""
        response = self.client.post(
            f'/api/v1/ads/{self.ad.id}/comments/',
            {'text': 'Отличное предложение!'},
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(self.ad.comments.count(), 1)

    def test_delete_other_comment(self):
        """Нельзя удалить чужой комментарий."""
        comment = self.ad.comments.create(
            text='Чужой комментарий', author=self.user2,
        )
        response = self.client.delete(
            f'/api/v1/ads/{self.ad.id}/comments/{comment.id}/'
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)