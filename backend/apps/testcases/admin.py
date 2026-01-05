from django.contrib import admin

from .models import TestCase, TestSuite


@admin.register(TestSuite)
class TestSuiteAdmin(admin.ModelAdmin):
    # Админка наборов.
    list_display = ("name", "project")
    search_fields = ("name",)


@admin.register(TestCase)
class TestCaseAdmin(admin.ModelAdmin):
    # Админка тест-кейсов.
    list_display = ("title", "suite", "type", "priority", "created_at")
    list_filter = ("type", "priority")
    search_fields = ("title",)
