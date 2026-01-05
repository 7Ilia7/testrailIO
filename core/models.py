from django.conf import settings
from django.db import models
from django.utils import timezone


# Базовый queryset с поддержкой мягкого удаления.
class SoftDeleteQuerySet(models.QuerySet):
    def delete(self):
        return super().update(is_deleted=True, deleted_at=timezone.now())

    def hard_delete(self):
        return super().delete()

    def alive(self):
        return self.filter(is_deleted=False)

    def dead(self):
        return self.filter(is_deleted=True)


class SoftDeleteManager(models.Manager):
    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db).filter(is_deleted=False)


# Абстрактная модель для мягкого удаления.
class SoftDeleteModel(models.Model):
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at"])


# Абстрактная модель с аудитом (кто/когда создал и обновил).
class AuditModel(SoftDeleteModel):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        related_name="%(class)s_created",
        on_delete=models.SET_NULL,
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        related_name="%(class)s_updated",
        on_delete=models.SET_NULL,
    )

    class Meta:
        abstract = True


# Проект, в рамках которого ведутся тестовые сущности.
class Project(AuditModel):
    name = models.CharField(max_length=255)
    key = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        indexes = [models.Index(fields=["key"], name="core_project_key_idx")]

    def __str__(self) -> str:
        return f"{self.key}: {self.name}"


# Роли пользователя на уровне проекта.
class ProjectMembership(AuditModel):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        QA_LEAD = "QA_LEAD", "QA Lead"
        QA = "QA", "QA"
        VIEWER = "VIEWER", "Viewer"

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="project_memberships")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.QA)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("project", "user")

    def __str__(self) -> str:
        return f"{self.user_id} -> {self.project_id} ({self.role})"


# Дерево тестовых наборов внутри проекта.
class TestSuite(AuditModel):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="suites")
    parent = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.CASCADE, related_name="children"
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.name


# Базовая карточка тест-кейса.
class TestCase(AuditModel):
    class Priority(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"
        CRITICAL = "CRITICAL", "Critical"

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        READY = "READY", "Ready"
        BLOCKED = "BLOCKED", "Blocked"
        DEPRECATED = "DEPRECATED", "Deprecated"

    class AutomationStatus(models.TextChoices):
        MANUAL = "MANUAL", "Manual"
        AUTOMATED = "AUTOMATED", "Automated"
        PARTIAL = "PARTIAL", "Partial"

    suite = models.ForeignKey(TestSuite, on_delete=models.CASCADE, related_name="cases")
    title = models.CharField(max_length=255)
    objective = models.TextField(blank=True)
    preconditions = models.TextField(blank=True)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    automation_status = models.CharField(
        max_length=20, choices=AutomationStatus.choices, default=AutomationStatus.MANUAL
    )
    environment = models.CharField(max_length=50, blank=True)

    def __str__(self) -> str:
        return self.title


# Шаги тест-кейса с явным порядком.
class TestStep(AuditModel):
    test_case = models.ForeignKey(TestCase, on_delete=models.CASCADE, related_name="steps")
    order_index = models.PositiveIntegerField()
    action = models.TextField()
    expected = models.TextField(blank=True)
    additional_info = models.TextField(blank=True)
    refs = models.TextField(blank=True)

    class Meta:
        ordering = ["order_index"]


# Вложения только ссылками (URL) без хранения файлов.
class TestAttachment(AuditModel):
    test_case = models.ForeignKey(TestCase, on_delete=models.CASCADE, related_name="attachments")
    name = models.CharField(max_length=255, blank=True)
    url = models.URLField()
    description = models.TextField(blank=True)


# План тестирования: объединение нескольких тест-ранов.
class TestPlan(AuditModel):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="plans")
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.name


# Тест-ран для выполнения набора кейсов.
class TestRun(AuditModel):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        FINISHED = "FINISHED", "Finished"
        ABORTED = "ABORTED", "Aborted"

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="runs")
    name = models.CharField(max_length=255)
    environment = models.CharField(max_length=50, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)

    def __str__(self) -> str:
        return self.name


# Связь план -> ран с порядком.
class TestPlanRun(AuditModel):
    plan = models.ForeignKey(TestPlan, on_delete=models.CASCADE, related_name="plan_runs")
    run = models.ForeignKey(TestRun, on_delete=models.CASCADE, related_name="plan_runs")
    order_index = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("plan", "run")
        ordering = ["order_index"]


# Связь ран -> кейс с порядком исполнения.
class TestRunCase(AuditModel):
    test_run = models.ForeignKey(TestRun, on_delete=models.CASCADE, related_name="run_cases")
    test_case = models.ForeignKey(TestCase, on_delete=models.CASCADE, related_name="run_cases")
    order_index = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("test_run", "test_case")
        ordering = ["order_index"]


# Результат исполнения кейса в рамках конкретного рана.
class TestResult(AuditModel):
    class Status(models.TextChoices):
        PASSED = "PASSED", "Passed"
        FAILED = "FAILED", "Failed"
        BLOCKED = "BLOCKED", "Blocked"
        SKIPPED = "SKIPPED", "Skipped"

    run_case = models.ForeignKey(TestRunCase, on_delete=models.CASCADE, related_name="results")
    status = models.CharField(max_length=20, choices=Status.choices)
    comment = models.TextField(blank=True)
    defects = models.JSONField(default=list, blank=True)
    executed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        related_name="executed_results",
        on_delete=models.SET_NULL,
    )
    execution_time_seconds = models.PositiveIntegerField(null=True, blank=True)
    environment = models.CharField(max_length=50, blank=True)


# Универсальная сущность трассировки (Jira/API/очереди/CRON/сервисы).
class TestArtifact(AuditModel):
    class LinkedObjectType(models.TextChoices):
        CASE = "CASE", "Case"
        RUN = "RUN", "Run"
        RESULT = "RESULT", "Result"

    class ArtifactType(models.TextChoices):
        JIRA = "JIRA", "Jira"
        API = "API", "API"
        QUEUE = "QUEUE", "Queue"
        CRON = "CRON", "Cron"
        LOG = "LOG", "Log"
        SERVICE = "SERVICE", "Service"

    linked_object_type = models.CharField(max_length=10, choices=LinkedObjectType.choices)
    linked_object_id = models.PositiveIntegerField()
    test_case = models.ForeignKey(
        TestCase, null=True, blank=True, related_name="artifacts", on_delete=models.CASCADE
    )
    test_run = models.ForeignKey(
        TestRun, null=True, blank=True, related_name="artifacts", on_delete=models.CASCADE
    )
    test_result = models.ForeignKey(
        TestResult, null=True, blank=True, related_name="artifacts", on_delete=models.CASCADE
    )
    type = models.CharField(max_length=10, choices=ArtifactType.choices)
    value = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["linked_object_type", "linked_object_id"], name="core_artifact_link_idx"),
            models.Index(fields=["type", "value"], name="core_artifact_type_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.type}:{self.value}"

    def save(self, *args, **kwargs):
        # Гарантируем консистентную связь с целевым объектом.
        if self.test_case_id:
            self.linked_object_type = self.LinkedObjectType.CASE
            self.linked_object_id = self.test_case_id
            self.test_run_id = None
            self.test_result_id = None
        elif self.test_run_id:
            self.linked_object_type = self.LinkedObjectType.RUN
            self.linked_object_id = self.test_run_id
            self.test_case_id = None
            self.test_result_id = None
        elif self.test_result_id:
            self.linked_object_type = self.LinkedObjectType.RESULT
            self.linked_object_id = self.test_result_id
            self.test_case_id = None
            self.test_run_id = None
        super().save(*args, **kwargs)
