from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ProjectMembershipViewSet,
    ProjectViewSet,
    ReportsViewSet,
    TestArtifactViewSet,
    TestAttachmentViewSet,
    TestCaseViewSet,
    TestPlanRunViewSet,
    TestPlanViewSet,
    TestResultViewSet,
    TestRunCaseViewSet,
    TestRunViewSet,
    TestStepViewSet,
    TestSuiteViewSet,
)

router = DefaultRouter()
# Основные маршруты API.
router.register(r"projects", ProjectViewSet, basename="project")
router.register(r"project-memberships", ProjectMembershipViewSet, basename="project-membership")
router.register(r"suites", TestSuiteViewSet, basename="suite")
router.register(r"cases", TestCaseViewSet, basename="case")
router.register(r"steps", TestStepViewSet, basename="step")
router.register(r"attachments", TestAttachmentViewSet, basename="attachment")
router.register(r"runs", TestRunViewSet, basename="run")
router.register(r"run-cases", TestRunCaseViewSet, basename="run-case")
router.register(r"results", TestResultViewSet, basename="result")
router.register(r"plans", TestPlanViewSet, basename="plan")
router.register(r"plan-runs", TestPlanRunViewSet, basename="plan-run")
router.register(r"artifacts", TestArtifactViewSet, basename="artifact")
router.register(r"reports", ReportsViewSet, basename="reports")

urlpatterns = [
    path("", include(router.urls)),
]
