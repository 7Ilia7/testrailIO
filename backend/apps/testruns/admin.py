from django.contrib import admin

from .models import TestRun, TestRunCase


@admin.register(TestRun)
class TestRunAdmin(admin.ModelAdmin):
    # Админка тест-ранов.
    list_display = ("name", "project", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("name",)


@admin.register(TestRunCase)
class TestRunCaseAdmin(admin.ModelAdmin):
    # Админка выполнения кейсов.
    list_display = ("test_run", "test_case", "status")
    list_filter = ("status",)
    search_fields = ("test_run__name", "test_case__title")
