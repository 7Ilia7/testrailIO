from rest_framework import serializers

from .models import TestRun, TestRunCase


class TestRunSerializer(serializers.ModelSerializer):
    # Сериализатор тест-рана.
    class Meta:
        model = TestRun
        fields = ["id", "project", "name", "status", "created_at"]
        read_only_fields = ["id", "created_at"]


class TestRunCaseSerializer(serializers.ModelSerializer):
    # Сериализатор записи кейса в ран.
    class Meta:
        model = TestRunCase
        fields = ["id", "test_run", "test_case", "status", "comment"]
        read_only_fields = ["id"]
