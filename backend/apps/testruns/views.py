from django.db.models import Count
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import TestRun, TestRunCase
from .serializers import TestRunCaseSerializer, TestRunSerializer


class TestRunViewSet(viewsets.ModelViewSet):
    # CRUD для тест-ранов + операции добавления кейсов и сводки.
    queryset = TestRun.objects.all().order_by("-created_at")
    serializer_class = TestRunSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        project_id = self.request.query_params.get("project_id")
        if project_id:
            queryset = queryset.filter(project_id=project_id)
        return queryset

    @action(detail=True, methods=["post"], url_path="add-cases")
    def add_cases(self, request, pk=None):
        # Добавляем список кейсов в ран, избегая дубликатов.
        test_run = self.get_object()
        test_case_ids = request.data.get("test_case_ids", [])
        created = 0
        for case_id in test_case_ids:
            obj, was_created = TestRunCase.objects.get_or_create(
                test_run=test_run, test_case_id=case_id
            )
            if was_created:
                created += 1
        return Response({"added": created}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["get"], url_path="summary")
    def summary(self, request, pk=None):
        # Сводка по статусам выполнения для конкретного рана.
        test_run = self.get_object()
        stats = (
            TestRunCase.objects.filter(test_run=test_run)
            .values("status")
            .annotate(count=Count("id"))
        )
        total = TestRunCase.objects.filter(test_run=test_run).count()
        return Response({"total": total, "by_status": list(stats)})


class TestRunCaseViewSet(viewsets.ModelViewSet):
    # CRUD для записей кейсов в ран.
    queryset = TestRunCase.objects.all().order_by("id")
    serializer_class = TestRunCaseSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        test_run_id = self.request.query_params.get("test_run_id")
        if test_run_id:
            queryset = queryset.filter(test_run_id=test_run_id)
        return queryset

    @action(detail=True, methods=["post"], url_path="update-status")
    def update_status(self, request, pk=None):
        # Обновление статуса и комментария по результату выполнения.
        run_case = self.get_object()
        status_value = request.data.get("status")
        comment = request.data.get("comment", "")
        if status_value:
            run_case.status = status_value
        run_case.comment = comment
        run_case.save(update_fields=["status", "comment"])
        serializer = self.get_serializer(run_case)
        return Response(serializer.data)
