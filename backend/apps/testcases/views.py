from rest_framework import viewsets

from .models import TestCase, TestSuite
from .serializers import TestCaseSerializer, TestSuiteSerializer


class TestSuiteViewSet(viewsets.ModelViewSet):
    # CRUD для тестовых наборов.
    queryset = TestSuite.objects.all().order_by("id")
    serializer_class = TestSuiteSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        project_id = self.request.query_params.get("project_id")
        if project_id:
            queryset = queryset.filter(project_id=project_id)
        return queryset


class TestCaseViewSet(viewsets.ModelViewSet):
    # CRUD для тест-кейсов с фильтрами по типу/приоритету/набору.
    queryset = TestCase.objects.all().order_by("-created_at")
    serializer_class = TestCaseSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        suite_id = self.request.query_params.get("suite_id")
        project_id = self.request.query_params.get("project_id")
        case_type = self.request.query_params.get("type")
        priority = self.request.query_params.get("priority")
        if suite_id:
            queryset = queryset.filter(suite_id=suite_id)
        if project_id:
            queryset = queryset.filter(suite__project_id=project_id)
        if case_type:
            queryset = queryset.filter(type=case_type)
        if priority:
            queryset = queryset.filter(priority=priority)
        return queryset
