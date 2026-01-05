from rest_framework.routers import DefaultRouter

from .views import TestRunCaseViewSet, TestRunViewSet

# Роутер для ранoв и run-case записей.
router = DefaultRouter()
router.register(r"", TestRunViewSet, basename="testruns")
router.register(r"run-cases", TestRunCaseViewSet, basename="run-cases")

urlpatterns = router.urls
