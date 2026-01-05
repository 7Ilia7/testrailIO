from rest_framework.routers import DefaultRouter

from .views import TestCaseViewSet, TestSuiteViewSet

# Роутер для наборов и кейсов.
router = DefaultRouter()
router.register(r"suites", TestSuiteViewSet, basename="suites")
router.register(r"cases", TestCaseViewSet, basename="cases")

urlpatterns = router.urls
