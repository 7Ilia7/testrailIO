from rest_framework.routers import DefaultRouter

from .views import ProjectViewSet

# Роутер проектов.
router = DefaultRouter()
router.register(r"", ProjectViewSet, basename="projects")

urlpatterns = router.urls
