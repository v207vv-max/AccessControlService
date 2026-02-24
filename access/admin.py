from django.contrib import admin

from .models import AccessRule, Action, Resource, Role, UserRole

admin.site.register(Role)
admin.site.register(Resource)
admin.site.register(Action)
admin.site.register(AccessRule)
admin.site.register(UserRole)
