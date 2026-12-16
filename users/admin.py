from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from users.models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'name', 'surname', 'is_active', 'is_staff')
    list_editable = ('is_active',)
    list_filter = ('is_active', 'is_staff')
    search_fields = ('email', 'name', 'surname')
    ordering = ('-date_joined',)
    readonly_fields = ('date_joined', 'last_login')
    filter_horizontal = ('favorites', 'groups', 'user_permissions')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Профиль', {
            'fields': (
                'name', 'surname', 'avatar', 'phone', 'github_url', 'about',
            ),
        }),
        ('Избранное', {'fields': ('favorites',)}),
        ('Права', {
            'fields': (
                'is_active', 'is_staff', 'is_superuser',
                'groups', 'user_permissions',
            ),
        }),
        ('Даты', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email', 'name', 'surname', 'password1', 'password2',
            ),
        }),
    )
