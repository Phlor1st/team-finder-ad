from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models

from core.validators import validate_github_url
from users.avatars import generate_avatar
from users.constants import (
    ABOUT_MAX_LENGTH,
    NAME_MAX_LENGTH,
    PHONE_MAX_LENGTH,
)
from users.managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField('Email', unique=True)
    name = models.CharField('Имя', max_length=NAME_MAX_LENGTH)
    surname = models.CharField('Фамилия', max_length=NAME_MAX_LENGTH)
    avatar = models.ImageField('Аватар', upload_to='avatars/')
    phone = models.CharField(
        'Телефон',
        max_length=PHONE_MAX_LENGTH,
        unique=True,
        null=True,
        blank=True,
        help_text='Формат: +7XXXXXXXXXX',
    )
    github_url = models.URLField(
        'GitHub', blank=True, validators=(validate_github_url,)
    )
    about = models.TextField(
        'О себе', max_length=ABOUT_MAX_LENGTH, blank=True
    )
    favorites = models.ManyToManyField(
        'projects.Project',
        verbose_name='Избранные проекты',
        related_name='interested_users',
        blank=True,
    )
    is_active = models.BooleanField('Активен', default=True)
    is_staff = models.BooleanField('Администратор', default=False)
    date_joined = models.DateTimeField(
        'Дата регистрации', auto_now_add=True
    )

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'surname']

    class Meta:
        verbose_name = 'пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ('-date_joined',)

    def __str__(self):
        return f'{self.name} {self.surname}'

    def save(self, *args, **kwargs):
        if not self.avatar:
            self.avatar = generate_avatar(self.name)
        if not self.phone:
            # NULL не участвует в UNIQUE, пустых строк в базе быть не должно.
            self.phone = None
        super().save(*args, **kwargs)
