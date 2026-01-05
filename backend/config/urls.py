from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

# Центральная маршрутизация API и админки.
urlpatterns = [
    path("admin/", admin.site.urls),
    # JWT endpoints.
    path("api/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/projects/", include("apps.projects.urls")),
    path("api/testcases/", include("apps.testcases.urls")),
    path("api/testruns/", include("apps.testruns.urls")),
]
