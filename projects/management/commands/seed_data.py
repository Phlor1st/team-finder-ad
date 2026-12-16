from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from projects.models import Project

User = get_user_model()

DEFAULT_PASSWORD = 'teamfinder123'

USERS = (
    ('anna@example.com', 'Анна', 'Смирнова', '+79130000001',
     'Бэкенд-разработчик, люблю Django и PostgreSQL.'),
    ('ivan@example.com', 'Иван', 'Петров', '+79130000002',
     'Фронтенд, React и TypeScript.'),
    ('maria@example.com', 'Мария', 'Кузнецова', '+79130000003',
     'Продуктовый дизайнер, Figma.'),
    ('dmitry@example.com', 'Дмитрий', 'Соколов', '+79130000004',
     'Data Science, Python, pandas.'),
    ('olga@example.com', 'Ольга', 'Волкова', '+79130000005',
     'Мобильная разработка на Kotlin.'),
    ('sergey@example.com', 'Сергей', 'Морозов', '+79130000006',
     'DevOps: Docker, CI/CD, Linux.'),
)

PROJECTS = (
    ('anna@example.com', 'Трекер привычек',
     'Веб-приложение для отслеживания ежедневных привычек.', 'open'),
    ('anna@example.com', 'Бот для учебных расписаний',
     'Telegram-бот, который присылает расписание пар.', 'closed'),
    ('ivan@example.com', 'Портфолио-конструктор',
     'Сервис для быстрой сборки сайта-портфолио.', 'open'),
    ('maria@example.com', 'Дизайн-система для стартапов',
     'Открытый набор компонентов и гайдлайнов.', 'open'),
    ('dmitry@example.com', 'Анализ цен на жильё',
     'Сбор данных и модель прогноза цен на квартиры.', 'open'),
    ('olga@example.com', 'Приложение для бега',
     'Android-приложение с планами тренировок.', 'open'),
    ('sergey@example.com', 'Шаблон CI для Django',
     'Готовый пайплайн GitHub Actions для Django-проектов.', 'open'),
)

PARTICIPANTS = {
    'Трекер привычек': ('ivan@example.com', 'maria@example.com'),
    'Портфолио-конструктор': ('anna@example.com', 'sergey@example.com'),
    'Анализ цен на жильё': ('anna@example.com',),
    'Приложение для бега': ('maria@example.com', 'dmitry@example.com'),
}

FAVORITES = {
    'anna@example.com': ('Портфолио-конструктор', 'Приложение для бега'),
    'ivan@example.com': ('Трекер привычек', 'Шаблон CI для Django'),
    'maria@example.com': ('Трекер привычек',),
    'dmitry@example.com': ('Дизайн-система для стартапов',),
}


class Command(BaseCommand):
    help = 'Создаёт тестовых пользователей и проекты (повторный запуск безопасен)'

    @transaction.atomic
    def handle(self, *args, **options):
        users = {}
        for email, name, surname, phone, about in USERS:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'name': name,
                    'surname': surname,
                    'phone': phone,
                    'about': about,
                },
            )
            if created:
                user.set_password(DEFAULT_PASSWORD)
                user.save()
            users[email] = user

        projects = {}
        for owner_email, name, description, status in PROJECTS:
            project, created = Project.objects.get_or_create(
                name=name,
                owner=users[owner_email],
                defaults={'description': description, 'status': status},
            )
            if created:
                project.participants.add(users[owner_email])
            projects[name] = project

        for name, emails in PARTICIPANTS.items():
            projects[name].participants.add(*(users[e] for e in emails))

        for email, names in FAVORITES.items():
            users[email].favorites.add(*(projects[n] for n in names))

        self.stdout.write(self.style.SUCCESS(
            f'Готово: {len(users)} пользователей, {len(projects)} проектов. '
            f'Пароль у всех: {DEFAULT_PASSWORD}'
        ))
