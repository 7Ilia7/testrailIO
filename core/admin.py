from django.contrib import admin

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


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    # Админ-панель для проектов.
    list_display = ("key", "name", "created_at")
    search_fields = ("key", "name")


@admin.register(ProjectMembership)
class ProjectMembershipAdmin(admin.ModelAdmin):
    list_display = ("project", "user", "role", "is_active")
    list_filter = ("role", "is_active")
    search_fields = ("project__name", "user__email")


class TestStepInline(admin.TabularInline):
    # Инлайн шагов для быстрого редактирования кейса.
    model = TestStep
    extra = 0
    fields = ("order_index", "action", "expected", "additional_info", "refs")
    ordering = ("order_index",)


class TestAttachmentInline(admin.TabularInline):
    # Инлайн вложений для кейса.
    model = TestAttachment
    extra = 0
    fields = ("name", "url", "description")


class TestCaseArtifactInline(admin.TabularInline):
    # Инлайн артефактов на уровне кейса.
    model = TestArtifact
    fk_name = "test_case"
    extra = 0
    fields = ("type", "value", "description")


@admin.register(TestCase)
class TestCaseAdmin(admin.ModelAdmin):
    # Основной экран кейсов: шаги, вложения, артефакты.
    list_display = ("title", "suite", "priority", "status", "automation_status")
    list_filter = ("suite__project", "priority", "status", "automation_status")
    search_fields = ("title", "artifacts__value")
    inlines = [TestStepInline, TestAttachmentInline, TestCaseArtifactInline]


@admin.register(TestSuite)
class TestSuiteAdmin(admin.ModelAdmin):
    list_display = ("name", "project", "parent")
    list_filter = ("project",)
    search_fields = ("name",)


class TestRunCaseInline(admin.TabularInline):
    # Инлайн кейсов, входящих в ран.
    model = TestRunCase
    extra = 0
    fields = ("test_case", "order_index")
    ordering = ("order_index",)


class TestRunArtifactInline(admin.TabularInline):
    # Инлайн артефактов на уровне рана.
    model = TestArtifact
    fk_name = "test_run"
    extra = 0
    fields = ("type", "value", "description")


@admin.register(TestRun)
class TestRunAdmin(admin.ModelAdmin):
    # Админ-панель ранoв с инлайном кейсов и артефактов.
    list_display = ("name", "project", "environment", "status", "created_at")
    list_filter = ("project", "status")
    search_fields = ("name",)
    inlines = [TestRunCaseInline, TestRunArtifactInline]


class TestResultArtifactInline(admin.TabularInline):
    # Инлайн артефактов на уровне результата.
    model = TestArtifact
    fk_name = "test_result"
    extra = 0
    fields = ("type", "value", "description")


@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    # История выполнения кейсов.
    list_display = ("run_case", "status", "executed_by", "created_at")
    list_filter = ("status",)
    search_fields = ("run_case__test_case__title", "artifacts__value")
    inlines = [TestResultArtifactInline]


@admin.register(TestPlan)
class TestPlanAdmin(admin.ModelAdmin):
    list_display = ("name", "project", "created_at")
    list_filter = ("project",)
    search_fields = ("name",)


@admin.register(TestPlanRun)
class TestPlanRunAdmin(admin.ModelAdmin):
    list_display = ("plan", "run", "order_index")
    list_filter = ("plan__project",)


@admin.register(TestArtifact)
class TestArtifactAdmin(admin.ModelAdmin):
    list_display = ("linked_object_type", "linked_object_id", "test_case", "test_run", "test_result", "type", "value")
    list_filter = ("linked_object_type", "type")
    search_fields = ("value",)


@admin.register(TestAttachment)
class TestAttachmentAdmin(admin.ModelAdmin):
    list_display = ("test_case", "url", "created_at")
    search_fields = ("url", "test_case__title")


@admin.register(TestStep)
class TestStepAdmin(admin.ModelAdmin):
    list_display = ("test_case", "order_index", "action")
    search_fields = ("test_case__title", "action")


@admin.register(TestRunCase)
class TestRunCaseAdmin(admin.ModelAdmin):
    list_display = ("test_run", "test_case", "order_index")
    list_filter = ("test_run__project",)
    search_fields = ("test_run__name", "test_case__title")
