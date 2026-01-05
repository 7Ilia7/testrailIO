#!/bin/sh
set -e

# Миграции и bootstrap делаем только в web-режиме, чтобы избежать гонок.
if [ "$RUN_MODE" != "worker" ]; then
  python manage.py migrate --noinput
  # Автоматический bootstrap суперпользователя из env (если задан).
  python manage.py bootstrap_superuser
fi

if [ "$RUN_MODE" = "worker" ]; then
  # Режим воркера для фоновых задач.
  celery -A testrailio worker -l info
else
  # Запуск API-сервера.
  gunicorn testrailio.wsgi:application --bind 0.0.0.0:8000 --workers "${WEB_CONCURRENCY:-3}"
fi
