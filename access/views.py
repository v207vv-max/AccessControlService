from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import AccessRule, Action, Resource, Role, UserRole
from .permissions import IsAccessAdmin
from .serializers import (
    AccessRuleSerializer,
    ActionSerializer,
    ResourceSerializer,
    RoleSerializer,
    UserRoleSerializer,
)


class RoleListCreateView(generics.ListCreateAPIView):
    queryset = Role.objects.all().order_by("id")
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, IsAccessAdmin]


class RoleDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, IsAccessAdmin]


class UserRoleListCreateView(generics.ListCreateAPIView):
    queryset = UserRole.objects.select_related("user", "role").all().order_by("id")
    serializer_class = UserRoleSerializer
    permission_classes = [IsAuthenticated, IsAccessAdmin]


class UserRoleDetailView(generics.DestroyAPIView):
    queryset = UserRole.objects.all()
    serializer_class = UserRoleSerializer
    permission_classes = [IsAuthenticated, IsAccessAdmin]


class ResourceListCreateView(generics.ListCreateAPIView):
    queryset = Resource.objects.all().order_by("id")
    serializer_class = ResourceSerializer
    permission_classes = [IsAuthenticated, IsAccessAdmin]


class ActionListCreateView(generics.ListCreateAPIView):
    queryset = Action.objects.all().order_by("id")
    serializer_class = ActionSerializer
    permission_classes = [IsAuthenticated, IsAccessAdmin]


class AccessRuleListCreateView(generics.ListCreateAPIView):
    queryset = AccessRule.objects.select_related("role", "resource", "action").all().order_by("id")
    serializer_class = AccessRuleSerializer
    permission_classes = [IsAuthenticated, IsAccessAdmin]


class AccessRuleDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = AccessRule.objects.all()
    serializer_class = AccessRuleSerializer
    permission_classes = [IsAuthenticated, IsAccessAdmin]
