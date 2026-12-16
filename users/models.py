from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models

from core.validators import validate_github_url
from users.avatars import generate_avatar
from users.constants import (
    ABOUT_MAX_LENGTH,
    NAME_MAX_LENGTH,
    PHONE_MAX_LENGTH,
)


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Укажите email')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        if not extra_fields['is_staff'] or not extra_fields['is_superuser']:
            raise ValueError(
                'У суперпользователя должны быть is_staff и is_superuser'
            )
        return self.create_user(email, password, **extra_fields)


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
