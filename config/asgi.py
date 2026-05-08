"""
ASGI config for classifieds-api project.

ASGI (Asynchronous Server Gateway Interface) — асинхронный аналог WSGI.
Нужен для WebSocket-соединений, SSE и других долгоживущих соединений.
В этом проекте не используется, но оставлен для будущего расширения.
"""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
application = get_asgi_application()