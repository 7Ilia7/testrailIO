from django.db import models


class TestSuite(models.Model):
    # Набор тест-кейсов в рамках проекта.
    project = models.ForeignKey("projects.Project", on_delete=models.CASCADE, related_name="suites")
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.name


class TestCase(models.Model):
    # Тест-кейс с шагами и ожидаемым результатом.
    class CaseType(models.TextChoices):
        MANUAL = "manual", "Manual"
        AUTOMATED = "automated", "Automated"

    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    suite = models.ForeignKey(TestSuite, on_delete=models.CASCADE, related_name="testcases")
    title = models.CharField(max_length=255)
    preconditions = models.TextField(blank=True)
    # Список шагов в формате JSON (например массив строк).
    steps = models.JSONField(default=list)
    expected_result = models.TextField(blank=True)
    type = models.CharField(max_length=20, choices=CaseType.choices, default=CaseType.MANUAL)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.MEDIUM)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.title
