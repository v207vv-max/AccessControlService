from django.urls import path

from .views import (
    AccessRuleDetailView,
    AccessRuleListCreateView,
    ActionListCreateView,
    ResourceListCreateView,
    RoleDetailView,
    RoleListCreateView,
    UserRoleDetailView,
    UserRoleListCreateView,
)

urlpatterns = [
    path("roles/", RoleListCreateView.as_view(), name="role-list-create"),
    path("roles/<int:pk>/", RoleDetailView.as_view(), name="role-detail"),
    path("user-roles/", UserRoleListCreateView.as_view(), name="user-role-list-create"),
    path("user-roles/<int:pk>/", UserRoleDetailView.as_view(), name="user-role-delete"),
    path("resources/", ResourceListCreateView.as_view(), name="resource-list-create"),
    path("actions/", ActionListCreateView.as_view(), name="action-list-create"),
    path("rules/", AccessRuleListCreateView.as_view(), name="rule-list-create"),
    path("rules/<int:pk>/", AccessRuleDetailView.as_view(), name="rule-detail"),
]
