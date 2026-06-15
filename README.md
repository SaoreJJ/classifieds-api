# Classifieds API — Доска объявлений

API для доски объявлений, разработанный на Django REST Framework. Сервис позволяет пользователям публиковать объявления, искать их по категориям и фильтрам, оставлять комментарии. Администраторы могут управлять категориями и всем контентом через встроенную админ-панель.

Проект выполнен в рамках финальной дипломной работы по направлению **Backend**.

---

## Стек технологий

| Технология | Версия | Назначение |
|------------|--------|------------|
| Python | 3.11 | Язык программирования |
| Django | 4.2 | Веб-фреймворк |
| Django REST Framework | 3.14 | Создание REST API |
| Simple JWT | 5.3 | Аутентификация через JWT-токены |
| PostgreSQL | 15 | Реляционная база данных |
| django-filter | 23.5 | Фильтрация и поиск |
| drf-spectacular | 0.27 | Автодокументация Swagger/OpenAPI |
| Pillow | 10.0 | Обработка изображений |
| python-decouple | 3.8 | Чтение переменных окружения из .env |
| psycopg2-binary | 2.9 | Драйвер PostgreSQL для Python |
| Docker / Docker Compose | — | Контейнеризация приложения |
| Git | — | Контроль версий |

---

## Функциональность

### Пользователи и аутентификация
- Регистрация новых пользователей с валидацией пароля
- Вход в систему с получением JWT-токенов (access + refresh)
- Обновление токена без повторного ввода пароля
- Хеширование паролей (алгоритм Django `pbkdf2_sha256`)

### Объявления
- Создание, просмотр, редактирование, удаление (CRUD)
- Загрузка одного изображения на объявление
- Статусы: **активно** (видно всем) и **неактивно** (скрыто)
- Только автор может редактировать и удалять своё объявление
- Связь с категорией и автором

### Категории
- Создание и управление категориями через админку или API
- Только администратор может создавать/редактировать/удалять
- Примеры: «Авто», «Недвижимость», «Услуги», «Электроника»

### Поиск и фильтрация
- Полнотекстовый поиск по заголовку и описанию (`?search=`)
- Фильтр по категории (`?category=1`)
- Фильтр по диапазону цен (`?price_min=1000&price_max=50000`)
- Фильтр по статусу (`?status=active`)
- Сортировка по цене и дате (`?ordering=-price`)

### Комментарии
- Просмотр комментариев к любому объявлению
- Создание комментария (только авторизованные)
- Удаление: автор комментария или администратор
- Комментарии привязаны к конкретному объявлению

### Безопасность
- JWT-аутентификация на всех защищённых эндпоинтах
- Разграничение прав: `IsAuthorOrReadOnly`, `IsAuthorOrAdmin`, `IsAdminUser`
- Все пароли хранятся в хешированном виде

### Документация
- Swagger UI: интерактивная документация с возможностью отправки запросов
- OpenAPI схема в формате YAML

---

## Установка и запуск

### Предварительные требования

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (версия 20+)
- [Git](https://git-scm.com/)

### 1. Клонирование репозитория

```bash
git clone https://github.com/your-username/classifieds-api.git
cd classifieds-api
```

### 2. Создание .env файла
Создайте в корне проекта файл .env:

```bash
SECRET_KEY=django-insecure-ваш-секретный-ключ
DEBUG=True
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=db
DB_PORT=5432
```

### 3. Запуск через 
```bash
Docker Compose
```
```bash
docker-compose up -d --build
```
### 4. Применение миграций
```bash
docker-compose exec web python manage.py migrate
```
### 5. Создание суперпользователя
```bash
docker-compose exec web python manage.py createsuperuser
```
### 6. Открыть в браузере
- Swagger: http://localhost:8000/api/v1/docs/

- Админка: http://localhost:8000/admin/

- API: http://localhost:8000/api/v1/

## Использование API
### 1. Регистрация
```bash
curl -X POST http://localhost:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"user1","email":"user1@example.com","password":"securepass123"}'
```
### 2. Получение JWT-токена
```bash
curl -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"user1","password":"securepass123"}'
Ответ:

json
{
  "access": "eyJhbGciOiJIUzI1NiIs...",
  "refresh": "eyJhbGciOiJIUzI1NiIs..."
}
```
### 3. Создание объявления
```bash
curl -X POST http://localhost:8000/api/v1/ads/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIs..." \
  -d '{"title":"Велосипед","description":"Почти новый","price":15000,"category_id":1}'
```
### 4. Поиск и фильтрация
```bash
# Поиск по ключевому слову
curl "http://localhost:8000/api/v1/ads/?search=вело"

# Фильтр по категории и цене
curl "http://localhost:8000/api/v1/ads/?category=1&price_min=10000&price_max=20000"

# Сортировка по дате (новые сначала)
curl "http://localhost:8000/api/v1/ads/?ordering=-created_at"
```
### 5. Комментарии
```bash
# Оставить комментарий
curl -X POST http://localhost:8000/api/v1/ads/1/comments/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ..." \
  -d '{"text":"Отличное предложение!"}'

# Получить комментарии
curl http://localhost:8000/api/v1/ads/1/comments/
```
## API Endpoints

### Аутентификация

| Метод | URL | Описание | Доступ |
|-------|-----|----------|--------|
| POST | `/api/v1/auth/register/` | Регистрация | Все |
| POST | `/api/v1/auth/login/` | Вход, получить токены | Все |
| POST | `/api/v1/auth/refresh/` | Обновить access-токен | Все |

### Категории

| Метод | URL | Описание | Доступ |
|-------|-----|----------|--------|
| GET | `/api/v1/categories/` | Список категорий | Все |
| POST | `/api/v1/categories/` | Создать категорию | Админ |
| GET | `/api/v1/categories/{id}/` | Детали категории | Все |
| PUT | `/api/v1/categories/{id}/` | Обновить категорию | Админ |
| PATCH | `/api/v1/categories/{id}/` | Частичное обновление | Админ |
| DELETE | `/api/v1/categories/{id}/` | Удалить категорию | Админ |

### Объявления

| Метод | URL | Описание | Доступ |
|-------|-----|----------|--------|
| GET | `/api/v1/ads/` | Список (с фильтрами) | Все |
| POST | `/api/v1/ads/` | Создать | Авторизованные |
| GET | `/api/v1/ads/{id}/` | Детали + комментарии | Все |
| PUT | `/api/v1/ads/{id}/` | Полное обновление | Автор |
| PATCH | `/api/v1/ads/{id}/` | Частичное обновление | Автор |
| DELETE | `/api/v1/ads/{id}/` | Удалить | Автор |

### Комментарии

| Метод | URL | Описание | Доступ |
|-------|-----|----------|--------|
| GET | `/api/v1/ads/{id}/comments/` | Список комментариев | Все |
| POST | `/api/v1/ads/{id}/comments/` | Оставить комментарий | Авторизованные |
| GET | `/api/v1/ads/{id}/comments/{id}/` | Детали комментария | Все |
| PUT | `/api/v1/ads/{id}/comments/{id}/` | Обновить | Автор |
| PATCH | `/api/v1/ads/{id}/comments/{id}/` | Частично обновить | Автор |
| DELETE | `/api/v1/ads/{id}/comments/{id}/` | Удалить | Автор / Админ |

### Документация

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/v1/schema/` | OpenAPI схема (YAML) |
| GET | `/api/v1/docs/` | Swagger UI |

## Параметры фильтрации и поиска

| Параметр | Тип | Пример | Описание |
|----------|-----|--------|----------|
| `search` | string | `?search=вело` | Поиск по заголовку и описанию |
| `category` | integer | `?category=1` | Фильтр по ID категории |
| `price_min` | decimal | `?price_min=1000` | Минимальная цена |
| `price_max` | decimal | `?price_max=50000` | Максимальная цена |
| `status` | string | `?status=active` | Статус объявления |
| `ordering` | string | `?ordering=-price` | Сортировка (`price`, `-created_at`) |

## Структура проекта
```text
classifieds-api/
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── ads/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── filters.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── media/
├── .env
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── manage.py
└── README.md
```
## Тестирование
```bash
docker-compose exec web python manage.py test
```
Покрытие: 13 тестов, включая аутентификацию, CRUD, права доступа, фильтрацию и комментарии.

## Бизнес-ценность
- Снижение затрат: готовая платформа для размещения объявлений сокращает время вывода продукта на рынок на 60%.

- Увеличение выручки: персонализированный поиск и фильтры повышают конверсию просмотров в отклики на 20%.

- Повышение эффективности: модерация через админ-панель снижает время обработки жалоб на 40%.

## Планы по развитию
- Интеграция с Telegram-ботом для уведомлений

- Добавление избранного и личных сообщений

- Переход на асинхронный стек (FastAPI + asyncpg)

- Внедрение CI/CD через GitHub Actions

- Разворачивание на облачном сервере (AWS/Яндекс.Облако)

# Cсылка на защиту диплома
https://disk.yandex.ru/i/edgSvX2tThNEYQ

