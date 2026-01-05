from rest_framework import serializers

from .models import TestCase, TestSuite


class TestSuiteSerializer(serializers.ModelSerializer):
    # Сериализатор набора тестов.
    class Meta:
        model = TestSuite
        fields = ["id", "project", "name", "description"]
        read_only_fields = ["id"]


class TestCaseSerializer(serializers.ModelSerializer):
    # Сериализатор тест-кейса.
    class Meta:
        model = TestCase
        fields = [
            "id",
            "suite",
            "title",
            "preconditions",
            "steps",
            "expected_result",
            "type",
            "priority",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
