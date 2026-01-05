from django.db import models


class Project(models.Model):
    # Проект верхнего уровня для группировки тестовой документации.
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name
