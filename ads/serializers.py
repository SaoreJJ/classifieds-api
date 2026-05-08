"""
Сериализаторы для преобразования моделей в JSON и обратно.

Каждый сериализатор отвечает за валидацию полей и формат вывода
для определённой модели: пользователь, категория, объявление, комментарий.
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Category, Ad, Comment

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """
    Сериализатор пользователя.

    Используется для регистрации новых пользователей и отображения
    информации об авторе объявления.
    """

    password = serializers.CharField(
        write_only=True,
        min_length=6,
        help_text='Пароль (минимум 6 символов)',
    )

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password')

    def create(self, validated_data):
        """Создаёт пользователя с хешированным паролем."""
        return User.objects.create_user(**validated_data)


class CategorySerializer(serializers.ModelSerializer):
    """
    Сериализатор категории.

    Простой CRUD без дополнительной логики.
    """

    class Meta:
        model = Category
        fields = '__all__'


class CommentSerializer(serializers.ModelSerializer):
    """
    Сериализатор комментария.

    Автор подставляется автоматически из запроса,
    в ответе отображается только имя пользователя.
    """

    author = serializers.ReadOnlyField(source='author.username')
    ad = serializers.ReadOnlyField(source='ad.id')

    class Meta:
        model = Comment
        fields = ('id', 'ad', 'author', 'text', 'created_at')
        read_only_fields = ('author', 'ad')


class AdListSerializer(serializers.ModelSerializer):
    """
    Сериализатор для списка объявлений.

    Облегчённая версия: только ключевые поля без полного описания
    и комментариев. Используется в GET /api/v1/ads/
    """

    author = serializers.ReadOnlyField(source='author.username')
    category = serializers.ReadOnlyField(source='category.name')

    class Meta:
        model = Ad
        fields = (
            'id', 'title', 'price', 'category',
            'author', 'status', 'image', 'created_at',
        )


class AdDetailSerializer(serializers.ModelSerializer):
    """
    Сериализатор для детального просмотра объявления.

    Включает полную информацию об авторе, категории и все комментарии.
    Используется в GET /api/v1/ads/{id}/
    """

    author = UserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=True,
        help_text='ID категории (только при создании/обновлении)',
    )
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = Ad
        fields = (
            'id', 'title', 'description', 'price',
            'category', 'category_id', 'author', 'status',
            'image', 'comments', 'created_at', 'updated_at',
        )
        read_only_fields = ('author',)

    def create(self, validated_data):
        """Подставляет текущего пользователя как автора при создании."""
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)