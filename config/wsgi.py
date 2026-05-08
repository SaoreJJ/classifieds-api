"""
WSGI config for classifieds-api project.

WSGI (Web Server Gateway Interface) — стандарт взаимодействия
между веб-сервером (Nginx, Gunicorn) и Django-приложением.
Используется для синхронной обработки HTTP-запросов.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
application = get_wsgi_application()