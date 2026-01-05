from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import (
    Project,
    ProjectMembership,
    TestArtifact,
    TestAttachment,
    TestCase,
    TestPlan,
    TestPlanRun,
    TestResult,
    TestRun,
    TestRunCase,
    TestStep,
    TestSuite,
)
from .permissions import AdminOnlyPermission, ProjectWritePermission, get_membership_role
from .serializers import (
    ProjectMembershipSerializer,
    ProjectSerializer,
    TestArtifactSerializer,
    TestAttachmentSerializer,
    TestCaseImportSerializer,
    TestCaseImportService,
    TestCaseSerializer,
    TestPlanRunSerializer,
    TestPlanSerializer,
    TestResultSerializer,
    TestRunCaseSerializer,
    TestRunDetailSerializer,
    TestRunReportSerializer,
    TestRunSerializer,
    TestStepSerializer,
    TestSuiteExportSerializer,
    TestSuiteSerializer,
)


class AuditViewSetMixin:
    # Автоматически проставляем аудит при create/update/delete.
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, updated_by=self.request.user)

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)

    def perform_destroy(self, instance):
        instance.updated_by = self.request.user
        instance.save(update_fields=["updated_by", "updated_at"])
        instance.delete()


class ProjectQuerysetMixin:
    # Фильтрация по доступным проектам пользователя.
    project_field = "project_id"

    def get_user_project_ids(self):
        if self.request.user.is_superuser:
            return Project.objects.values_list("id", flat=True)
        return ProjectMembership.objects.filter(
            user=self.request.user, is_active=True
        ).values_list("project_id", flat=True)

    def filter_queryset(self, queryset):
        queryset = super().filter_queryset(queryset)
        project_ids = self.get_user_project_ids()
        return queryset.filter(**{f"{self.project_field}__in": project_ids})


class ProjectViewSet(AuditViewSetMixin, viewsets.ModelViewSet):
    # Управление проектами (создание/изменение только ADMIN).
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer

    def get_queryset(self):
        if self.request.user.is_superuser:
            return Project.objects.all()
        return Project.objects.filter(memberships__user=self.request.user, memberships__is_active=True)

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [AdminOnlyPermission()]
        return super().get_permissions()

    def get_project_id_for_write(self, request):
        if self.action == "create":
            return None
        return getattr(self.get_object(), "id", None)

    def get_project_id_from_object(self, obj):
        return obj.id


class ProjectMembershipViewSet(AuditViewSetMixin, viewsets.ModelViewSet):
    # Управление ролями пользователей в проектах.
    queryset = ProjectMembership.objects.all()
    serializer_class = ProjectMembershipSerializer
    permission_classes = [ProjectWritePermission]

    def get_project_id_for_write(self, request):
        return request.data.get("project")

    def get_project_id_from_object(self, obj):
        return obj.project_id

    def get_queryset(self):
        if self.request.user.is_superuser:
            return ProjectMembership.objects.all()
        return ProjectMembership.objects.filter(
            project__memberships__user=self.request.user,
            project__memberships__is_active=True,
        )


class TestSuiteViewSet(AuditViewSetMixin, ProjectQuerysetMixin, viewsets.ModelViewSet):
    # Иерархия тестовых наборов + импорт/экспорт.
    queryset = TestSuite.objects.all()
    serializer_class = TestSuiteSerializer
    permission_classes = [ProjectWritePermission]
    project_field = "project_id"

    def get_project_id_for_write(self, request):
        return request.data.get("project") or getattr(self.get_object(), "project_id", None)

    def get_project_id_from_object(self, obj):
        return obj.project_id

    @action(detail=True, methods=["post"], url_path="import/json")
    def import_json(self, request, pk=None):
        # JSON-импорт кейса со строгой валидацией.
        suite = self.get_object()
        serializer = TestCaseImportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.validated_data
        test_case = TestCaseImportService.create_case_from_payload(
            suite=suite, payload=payload, actor=request.user
        )
        output = TestCaseSerializer(test_case, context={"request": request}).data
        return Response(output, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"], url_path="export")
    def export(self, request, pk=None):
        # Экспорт suite с деревом и кейсами.
        suite = self.get_object()
        serializer = TestSuiteExportSerializer(suite, context={"request": request})
        return Response(serializer.data)


class TestCaseViewSet(AuditViewSetMixin, ProjectQuerysetMixin, viewsets.ModelViewSet):
    # CRUD для тест-кейсов.
    queryset = TestCase.objects.all()
    serializer_class = TestCaseSerializer
    permission_classes = [ProjectWritePermission]
    project_field = "suite__project_id"

    def get_project_id_for_write(self, request):
        if self.action == "create":
            suite_id = request.data.get("suite")
            if not suite_id:
                return None
            return TestSuite.objects.filter(id=suite_id).values_list("project_id", flat=True).first()
        return getattr(self.get_object().suite, "project_id", None)

    def get_project_id_from_object(self, obj):
        return obj.suite.project_id

    @action(detail=True, methods=["get"], url_path="export")
    def export(self, request, pk=None):
        # Экспорт кейса с шагами/артефактами.
        test_case = self.get_object()
        serializer = TestCaseSerializer(test_case, context={"request": request})
        return Response(serializer.data)


class TestStepViewSet(AuditViewSetMixin, ProjectQuerysetMixin, viewsets.ModelViewSet):
    queryset = TestStep.objects.all()
    serializer_class = TestStepSerializer
    permission_classes = [ProjectWritePermission]
    project_field = "test_case__suite__project_id"

    def get_project_id_for_write(self, request):
        if self.action == "create":
            case_id = request.data.get("test_case")
            if not case_id:
                return None
            return TestCase.objects.filter(id=case_id).values_list("suite__project_id", flat=True).first()
        return self.get_object().test_case.suite.project_id

    def get_project_id_from_object(self, obj):
        return obj.test_case.suite.project_id


class TestAttachmentViewSet(AuditViewSetMixin, ProjectQuerysetMixin, viewsets.ModelViewSet):
    queryset = TestAttachment.objects.all()
    serializer_class = TestAttachmentSerializer
    permission_classes = [ProjectWritePermission]
    project_field = "test_case__suite__project_id"

    def get_project_id_for_write(self, request):
        if self.action == "create":
            case_id = request.data.get("test_case")
            if not case_id:
                return None
            return TestCase.objects.filter(id=case_id).values_list("suite__project_id", flat=True).first()
        return self.get_object().test_case.suite.project_id

    def get_project_id_from_object(self, obj):
        return obj.test_case.suite.project_id


class TestRunViewSet(AuditViewSetMixin, ProjectQuerysetMixin, viewsets.ModelViewSet):
    # Управление ранами и повторным прогоном failed.
    queryset = TestRun.objects.all()
    serializer_class = TestRunSerializer
    permission_classes = [ProjectWritePermission]
    project_field = "project_id"

    def get_serializer_class(self):
        if self.action in {"retrieve", "export"}:
            return TestRunDetailSerializer
        if self.action == "report":
            return TestRunReportSerializer
        return TestRunSerializer

    def get_project_id_for_write(self, request):
        return request.data.get("project") or getattr(self.get_object(), "project_id", None)

    def get_project_id_from_object(self, obj):
        return obj.project_id

    @action(detail=True, methods=["post"], url_path="rerun-failed")
    def rerun_failed(self, request, pk=None):
        # Создаем новый ран из failed-кейсов последнего прогона.
        test_run = self.get_object()
        failed_case_ids = (
            TestResult.objects.filter(
                run_case__test_run=test_run,
                status=TestResult.Status.FAILED,
            )
            .values_list("run_case__test_case_id", flat=True)
            .distinct()
        )
        if not failed_case_ids:
            return Response({"detail": "No failed cases found."}, status=status.HTTP_400_BAD_REQUEST)

        new_run = TestRun.objects.create(
            project=test_run.project,
            name=f"{test_run.name} (rerun {timezone.now().strftime('%Y-%m-%d %H:%M:%S')})",
            environment=test_run.environment,
            status=TestRun.Status.ACTIVE,
            created_by=request.user,
            updated_by=request.user,
        )
        run_cases = []
        for index, case_id in enumerate(failed_case_ids, start=1):
            run_cases.append(
                TestRunCase(
                    test_run=new_run,
                    test_case_id=case_id,
                    order_index=index,
                    created_by=request.user,
                    updated_by=request.user,
                )
            )
        TestRunCase.objects.bulk_create(run_cases)
        serializer = TestRunDetailSerializer(new_run, context={"request": request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"], url_path="export")
    def export(self, request, pk=None):
        # Экспорт рана с кейсами.
        test_run = self.get_object()
        serializer = TestRunDetailSerializer(test_run, context={"request": request})
        return Response(serializer.data)

    @action(detail=True, methods=["get"], url_path="report")
    def report(self, request, pk=None):
        # Отчет рана с результатами по кейсам.
        test_run = self.get_object()
        serializer = TestRunReportSerializer(test_run, context={"request": request})
        return Response(serializer.data)


class TestRunCaseViewSet(AuditViewSetMixin, ProjectQuerysetMixin, viewsets.ModelViewSet):
    queryset = TestRunCase.objects.all()
    serializer_class = TestRunCaseSerializer
    permission_classes = [ProjectWritePermission]
    project_field = "test_run__project_id"

    def get_project_id_for_write(self, request):
        if self.action == "create":
            run_id = request.data.get("test_run")
            if not run_id:
                return None
            return TestRun.objects.filter(id=run_id).values_list("project_id", flat=True).first()
        return self.get_object().test_run.project_id

    def get_project_id_from_object(self, obj):
        return obj.test_run.project_id


class TestResultViewSet(AuditViewSetMixin, ProjectQuerysetMixin, viewsets.ModelViewSet):
    # Результаты исполнения кейсов.
    queryset = TestResult.objects.all()
    serializer_class = TestResultSerializer
    permission_classes = [ProjectWritePermission]
    project_field = "run_case__test_run__project_id"

    def get_project_id_for_write(self, request):
        if self.action == "create":
            run_case_id = request.data.get("run_case")
            if not run_case_id:
                return None
            return TestRunCase.objects.filter(id=run_case_id).values_list(
                "test_run__project_id", flat=True
            ).first()
        return self.get_object().run_case.test_run.project_id

    def get_project_id_from_object(self, obj):
        return obj.run_case.test_run.project_id

    def perform_create(self, serializer):
        # Если executed_by не указан, ставим текущего пользователя.
        executed_by = serializer.validated_data.get("executed_by") if hasattr(serializer, "validated_data") else None
        if not executed_by:
            serializer.save(
                created_by=self.request.user,
                updated_by=self.request.user,
                executed_by=self.request.user,
            )
        else:
            serializer.save(created_by=self.request.user, updated_by=self.request.user)


class TestPlanViewSet(AuditViewSetMixin, ProjectQuerysetMixin, viewsets.ModelViewSet):
    # План тестирования (группа ранoв).
    queryset = TestPlan.objects.all()
    serializer_class = TestPlanSerializer
    permission_classes = [ProjectWritePermission]
    project_field = "project_id"

    def get_project_id_for_write(self, request):
        return request.data.get("project") or getattr(self.get_object(), "project_id", None)

    def get_project_id_from_object(self, obj):
        return obj.project_id


class TestPlanRunViewSet(AuditViewSetMixin, ProjectQuerysetMixin, viewsets.ModelViewSet):
    queryset = TestPlanRun.objects.all()
    serializer_class = TestPlanRunSerializer
    permission_classes = [ProjectWritePermission]
    project_field = "plan__project_id"

    def get_project_id_for_write(self, request):
        if self.action == "create":
            plan_id = request.data.get("plan")
            if not plan_id:
                return None
            return TestPlan.objects.filter(id=plan_id).values_list("project_id", flat=True).first()
        return self.get_object().plan.project_id

    def get_project_id_from_object(self, obj):
        return obj.plan.project_id


class TestArtifactViewSet(AuditViewSetMixin, viewsets.ModelViewSet):
    # CRUD для артефактов трассировки с доступом по проекту.
    queryset = TestArtifact.objects.all()
    serializer_class = TestArtifactSerializer
    permission_classes = [ProjectWritePermission]

    def get_queryset(self):
        if self.request.user.is_superuser:
            return TestArtifact.objects.all()

        project_ids = ProjectMembership.objects.filter(
            user=self.request.user, is_active=True
        ).values_list("project_id", flat=True)
        return TestArtifact.objects.filter(
            Q(test_case__suite__project_id__in=project_ids)
            | Q(test_run__project_id__in=project_ids)
            | Q(test_result__run_case__test_run__project_id__in=project_ids)
        )

    def get_project_id_for_write(self, request):
        linked_type = request.data.get("linked_object_type")
        linked_id = request.data.get("linked_object_id")
        if not linked_type or not linked_id:
            return None
        if linked_type == TestArtifact.LinkedObjectType.CASE:
            return TestCase.objects.filter(id=linked_id).values_list("suite__project_id", flat=True).first()
        if linked_type == TestArtifact.LinkedObjectType.RUN:
            return TestRun.objects.filter(id=linked_id).values_list("project_id", flat=True).first()
        if linked_type == TestArtifact.LinkedObjectType.RESULT:
            return TestResult.objects.filter(id=linked_id).values_list(
                "run_case__test_run__project_id", flat=True
            ).first()
        return None

    def get_project_id_from_object(self, obj):
        if obj.test_case_id:
            return obj.test_case.suite.project_id
        if obj.test_run_id:
            return obj.test_run.project_id
        if obj.test_result_id:
            return obj.test_result.run_case.test_run.project_id
        return None


class ReportsViewSet(viewsets.ViewSet):
    # Отчеты/аналитика по проекту, доступны только участникам проекта.
    def _project_id(self, request):
        project_id = request.query_params.get("project_id")
        if not project_id:
            return None
        role = get_membership_role(request.user, project_id)
        if role is None:
            return None
        return project_id

    @action(detail=False, methods=["get"], url_path="cases-by-status")
    def cases_by_status(self, request):
        project_id = self._project_id(request)
        if not project_id:
            return Response({"detail": "project_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        data = (
            TestCase.objects.filter(suite__project_id=project_id)
            .values("status")
            .annotate(count=Count("id"))
            .order_by("status")
        )
        return Response(list(data))

    @action(detail=False, methods=["get"], url_path="cases-by-priority")
    def cases_by_priority(self, request):
        project_id = self._project_id(request)
        if not project_id:
            return Response({"detail": "project_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        data = (
            TestCase.objects.filter(suite__project_id=project_id)
            .values("priority")
            .annotate(count=Count("id"))
            .order_by("priority")
        )
        return Response(list(data))

    @action(detail=False, methods=["get"], url_path="execution-pass-rate")
    def execution_pass_rate(self, request):
        project_id = self._project_id(request)
        if not project_id:
            return Response({"detail": "project_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        results = TestResult.objects.filter(run_case__test_run__project_id=project_id)
        total = results.count()
        passed = results.filter(status=TestResult.Status.PASSED).count()
        pass_rate = (passed / total * 100) if total else 0
        return Response({"total": total, "passed": passed, "pass_rate": round(pass_rate, 2)})

    @action(detail=False, methods=["get"], url_path="most-failed")
    def most_failed(self, request):
        project_id = self._project_id(request)
        if not project_id:
            return Response({"detail": "project_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        data = (
            TestResult.objects.filter(
                run_case__test_run__project_id=project_id,
                status=TestResult.Status.FAILED,
            )
            .values("run_case__test_case_id", "run_case__test_case__title")
            .annotate(failed_count=Count("id"))
            .order_by("-failed_count")[:10]
        )
        return Response(list(data))

    @action(detail=False, methods=["get"], url_path="coverage-per-suite")
    def coverage_per_suite(self, request):
        project_id = self._project_id(request)
        if not project_id:
            return Response({"detail": "project_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        suites = TestSuite.objects.filter(project_id=project_id)
        response = []
        for suite in suites:
            total = TestCase.objects.filter(suite=suite).count()
            executed = TestResult.objects.filter(
                run_case__test_case__suite=suite
            ).values("run_case__test_case_id").distinct().count()
            coverage = (executed / total * 100) if total else 0
            response.append(
                {
                    "suite_id": suite.id,
                    "suite_name": suite.name,
                    "total_cases": total,
                    "executed_cases": executed,
                    "coverage_percent": round(coverage, 2),
                }
            )
        return Response(response)

    @action(detail=False, methods=["get"], url_path="automation-coverage")
    def automation_coverage(self, request):
        project_id = self._project_id(request)
        if not project_id:
            return Response({"detail": "project_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        total = TestCase.objects.filter(suite__project_id=project_id).count()
        automated = TestCase.objects.filter(
            suite__project_id=project_id,
            automation_status=TestCase.AutomationStatus.AUTOMATED,
        ).count()
        coverage = (automated / total * 100) if total else 0
        return Response({"total": total, "automated": automated, "automation_coverage": round(coverage, 2)})
