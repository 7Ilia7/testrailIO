from django.db import transaction
from rest_framework import serializers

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


class AuditModelSerializer(serializers.ModelSerializer):
    # Базовый сериализатор для аудита (поля только на чтение).
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)
    updated_by = serializers.PrimaryKeyRelatedField(read_only=True)


class ProjectSerializer(AuditModelSerializer):
    class Meta:
        model = Project
        fields = ["id", "name", "key", "description", "created_at", "updated_at", "created_by", "updated_by"]


class ProjectMembershipSerializer(AuditModelSerializer):
    class Meta:
        model = ProjectMembership
        fields = ["id", "project", "user", "role", "is_active", "created_at", "updated_at", "created_by", "updated_by"]


class TestArtifactSerializer(AuditModelSerializer):
    # Артефакт возвращаем с привязкой к объекту (read-only поля).
    test_case = serializers.PrimaryKeyRelatedField(read_only=True)
    test_run = serializers.PrimaryKeyRelatedField(read_only=True)
    test_result = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = TestArtifact
        fields = [
            "id",
            "linked_object_type",
            "linked_object_id",
            "test_case",
            "test_run",
            "test_result",
            "type",
            "value",
            "description",
            "created_at",
            "updated_at",
            "created_by",
            "updated_by",
        ]

    def validate(self, attrs):
        # Преобразуем generic link в конкретную FK для унификации данных.
        linked_type = attrs.get("linked_object_type")
        linked_id = attrs.get("linked_object_id")
        if linked_type and linked_id:
            if linked_type == TestArtifact.LinkedObjectType.CASE:
                attrs["test_case_id"] = linked_id
            elif linked_type == TestArtifact.LinkedObjectType.RUN:
                attrs["test_run_id"] = linked_id
            elif linked_type == TestArtifact.LinkedObjectType.RESULT:
                attrs["test_result_id"] = linked_id
        return attrs


class TestAttachmentSerializer(AuditModelSerializer):
    class Meta:
        model = TestAttachment
        fields = ["id", "test_case", "name", "url", "description", "created_at", "updated_at", "created_by", "updated_by"]


class TestStepSerializer(AuditModelSerializer):
    class Meta:
        model = TestStep
        fields = [
            "id",
            "test_case",
            "order_index",
            "action",
            "expected",
            "additional_info",
            "refs",
            "created_at",
            "updated_at",
            "created_by",
            "updated_by",
        ]


class TestCaseSerializer(AuditModelSerializer):
    # Полный кейс с шагами, вложениями и артефактами.
    steps = TestStepSerializer(many=True, read_only=True)
    attachments = TestAttachmentSerializer(many=True, read_only=True)
    artifacts = serializers.SerializerMethodField()

    class Meta:
        model = TestCase
        fields = [
            "id",
            "suite",
            "title",
            "objective",
            "preconditions",
            "priority",
            "status",
            "automation_status",
            "environment",
            "steps",
            "attachments",
            "artifacts",
            "created_at",
            "updated_at",
            "created_by",
            "updated_by",
        ]

    def get_artifacts(self, obj):
        return TestArtifactSerializer(obj.artifacts.all(), many=True).data


class TestSuiteSerializer(AuditModelSerializer):
    class Meta:
        model = TestSuite
        fields = ["id", "project", "parent", "name", "description", "created_at", "updated_at", "created_by", "updated_by"]


class RecursiveField(serializers.Serializer):
    # Вспомогательное поле для древовидного экспорта suite.
    def to_representation(self, value):
        serializer = self.parent.parent.__class__(value, context=self.context)
        return serializer.data


class TestSuiteExportSerializer(TestSuiteSerializer):
    cases = TestCaseSerializer(many=True, read_only=True)
    children = RecursiveField(many=True, read_only=True)

    class Meta(TestSuiteSerializer.Meta):
        fields = TestSuiteSerializer.Meta.fields + ["cases", "children"]


class TestRunCaseSerializer(AuditModelSerializer):
    class Meta:
        model = TestRunCase
        fields = ["id", "test_run", "test_case", "order_index", "created_at", "updated_at", "created_by", "updated_by"]


class TestResultSerializer(AuditModelSerializer):
    # Результат с артефактами трассировки.
    artifacts = serializers.SerializerMethodField()

    class Meta:
        model = TestResult
        fields = [
            "id",
            "run_case",
            "status",
            "comment",
            "defects",
            "executed_by",
            "execution_time_seconds",
            "environment",
            "artifacts",
            "created_at",
            "updated_at",
            "created_by",
            "updated_by",
        ]

    def get_artifacts(self, obj):
        return TestArtifactSerializer(obj.artifacts.all(), many=True).data


class TestRunCaseReportSerializer(TestRunCaseSerializer):
    # Расширенный репорт ран-кейса с результатами.
    results = TestResultSerializer(many=True, read_only=True)

    class Meta(TestRunCaseSerializer.Meta):
        fields = TestRunCaseSerializer.Meta.fields + ["results"]


class TestRunSerializer(AuditModelSerializer):
    class Meta:
        model = TestRun
        fields = [
            "id",
            "project",
            "name",
            "environment",
            "status",
            "created_at",
            "updated_at",
            "created_by",
            "updated_by",
        ]


class TestRunDetailSerializer(TestRunSerializer):
    # Детализация рана с кейсами (без результатов).
    run_cases = TestRunCaseSerializer(many=True, read_only=True)

    class Meta(TestRunSerializer.Meta):
        fields = TestRunSerializer.Meta.fields + ["run_cases"]


class TestRunReportSerializer(TestRunSerializer):
    # Полный отчет рана с результатами по каждому кейсу.
    run_cases = TestRunCaseReportSerializer(many=True, read_only=True)

    class Meta(TestRunSerializer.Meta):
        fields = TestRunSerializer.Meta.fields + ["run_cases"]


class TestPlanSerializer(AuditModelSerializer):
    class Meta:
        model = TestPlan
        fields = ["id", "project", "name", "description", "created_at", "updated_at", "created_by", "updated_by"]


class TestPlanRunSerializer(AuditModelSerializer):
    class Meta:
        model = TestPlanRun
        fields = ["id", "plan", "run", "order_index", "created_at", "updated_at", "created_by", "updated_by"]


class TestCaseImportArtifactSerializer(serializers.Serializer):
    # Валидация артефактов в JSON-импорте.
    type = serializers.ChoiceField(choices=TestArtifact.ArtifactType.choices)
    value = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True)


class TestCaseImportStepSerializer(serializers.Serializer):
    # Валидация шагов в JSON-импорте.
    action = serializers.CharField()
    expected = serializers.CharField(required=False, allow_blank=True)
    additional_info = serializers.CharField(required=False, allow_blank=True)
    refs = serializers.CharField(required=False, allow_blank=True)


class TestCaseImportSerializer(serializers.Serializer):
    # Строгая схема импорта JSON в тест-кейс.
    title = serializers.CharField(max_length=255)
    objective = serializers.CharField(required=False, allow_blank=True)
    preconditions = serializers.CharField(required=False, allow_blank=True)
    priority = serializers.ChoiceField(choices=TestCase.Priority.choices)
    status = serializers.ChoiceField(choices=TestCase.Status.choices, required=False)
    automation_status = serializers.ChoiceField(choices=TestCase.AutomationStatus.choices, required=False)
    environment = serializers.CharField(max_length=50, required=False, allow_blank=True)
    artifacts = TestCaseImportArtifactSerializer(many=True, required=False)
    steps = TestCaseImportStepSerializer(many=True, required=False)

    def create(self, validated_data):
        raise NotImplementedError


class TestCaseImportService:
    @staticmethod
    @transaction.atomic
    def create_case_from_payload(*, suite, payload, actor):
        # Создаем кейс, затем шаги и артефакты, сохраняя порядок.
        artifacts = payload.pop("artifacts", [])
        steps = payload.pop("steps", [])
        test_case = TestCase.objects.create(suite=suite, created_by=actor, updated_by=actor, **payload)

        step_objects = []
        for index, step in enumerate(steps, start=1):
            step_objects.append(
                TestStep(
                    test_case=test_case,
                    order_index=index,
                    action=step.get("action"),
                    expected=step.get("expected", ""),
                    additional_info=step.get("additional_info", ""),
                    refs=step.get("refs", ""),
                    created_by=actor,
                    updated_by=actor,
                )
            )
        if step_objects:
            TestStep.objects.bulk_create(step_objects)

        artifact_objects = []
        for artifact in artifacts:
            artifact_objects.append(
                TestArtifact(
                    test_case=test_case,
                    linked_object_type=TestArtifact.LinkedObjectType.CASE,
                    linked_object_id=test_case.id,
                    type=artifact.get("type"),
                    value=artifact.get("value"),
                    description=artifact.get("description", ""),
                    created_by=actor,
                    updated_by=actor,
                )
            )
        if artifact_objects:
            TestArtifact.objects.bulk_create(artifact_objects)

        return test_case
