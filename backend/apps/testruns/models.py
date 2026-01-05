from django.db import models


class TestRun(models.Model):
    # Запуск тестирования по проекту.
    class Status(models.TextChoices):
        NEW = "new", "New"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"

    project = models.ForeignKey("projects.Project", on_delete=models.CASCADE, related_name="testruns")
    name = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name


class TestRunCase(models.Model):
    # Связка кейса с ранoм и статусом выполнения.
    class Status(models.TextChoices):
        PASS = "pass", "Pass"
        FAIL = "fail", "Fail"
        BLOCKED = "blocked", "Blocked"
        UNTESTED = "untested", "Untested"

    test_run = models.ForeignKey(TestRun, on_delete=models.CASCADE, related_name="run_cases")
    test_case = models.ForeignKey("testcases.TestCase", on_delete=models.CASCADE, related_name="run_cases")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UNTESTED)
    comment = models.TextField(blank=True)

    class Meta:
        unique_together = ("test_run", "test_case")
