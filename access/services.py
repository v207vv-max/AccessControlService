from .models import AccessRule, UserRole


def user_has_admin_role(user) -> bool:
    if not user or not user.is_authenticated:
        return False
    if getattr(user, "is_superuser", False):
        return True
    return UserRole.objects.filter(user=user, role__code="admin").exists()


def user_has_access(user, resource_code: str, action_code: str) -> bool:
    if not user or not user.is_authenticated:
        return False
    if getattr(user, "is_superuser", False):
        return True

    role_ids = UserRole.objects.filter(user=user).values_list("role_id", flat=True)
    if not role_ids:
        return False

    return AccessRule.objects.filter(
        role_id__in=role_ids,
        resource__code=resource_code,
        action__code=action_code,
        is_allowed=True,
    ).exists()
