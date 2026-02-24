from django.conf import settings
from django.db import models


class Role(models.Model):
    code = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=128)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "access_roles"

    def __str__(self) -> str:
        return self.name


class Resource(models.Model):
    code = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=128)

    class Meta:
        db_table = "access_resources"

    def __str__(self) -> str:
        return self.code


class Action(models.Model):
    code = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=128)

    class Meta:
        db_table = "access_actions"

    def __str__(self) -> str:
        return self.code


class AccessRule(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="rules")
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name="rules")
    action = models.ForeignKey(Action, on_delete=models.CASCADE, related_name="rules")
    is_allowed = models.BooleanField(default=True)

    class Meta:
        db_table = "access_rules"
        unique_together = ("role", "resource", "action")

    def __str__(self) -> str:
        return f"{self.role.code}:{self.resource.code}:{self.action.code}={self.is_allowed}"


class UserRole(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="role_links")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_links")

    class Meta:
        db_table = "access_user_roles"
        unique_together = ("user", "role")

    def __str__(self) -> str:
        return f"{self.user_id}:{self.role.code}"
