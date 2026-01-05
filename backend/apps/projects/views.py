from rest_framework import viewsets

from .models import Project
from .serializers import ProjectSerializer


class ProjectViewSet(viewsets.ModelViewSet):
    # CRUD для проектов.
    queryset = Project.objects.all().order_by("-created_at")
    serializer_class = ProjectSerializer
