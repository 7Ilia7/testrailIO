from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


def healthcheck(_request):
    # Легкий healthcheck для балансировщика/мониторинга.
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    # JWT аутентификация.
    path("api/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # Основной API.
    path("api/", include("core.urls")),
    path("health/", healthcheck, name="healthcheck"),
]
