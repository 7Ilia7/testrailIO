import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "testrailio.settings")

app = Celery("testrailio")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
