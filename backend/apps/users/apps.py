from django.apps import AppConfig


class UsersConfig(AppConfig):
    # Заглушка под будущую кастомизацию пользователей.
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.users"
