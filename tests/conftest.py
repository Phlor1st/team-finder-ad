import pytest
from django.test import Client

from projects.models import Project


@pytest.fixture(autouse=True)
def media_tmp(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / 'media'


@pytest.fixture
def make_user(django_user_model):
    def make(email, name='Тест', surname='Тестов', **kwargs):
        return django_user_model.objects.create_user(
            email=email, password='pass', name=name, surname=surname, **kwargs
        )
    return make


@pytest.fixture
def owner(make_user):
    return make_user('owner@test.ru', name='Олег')


@pytest.fixture
def other(make_user):
    return make_user('other@test.ru', name='Вера')


@pytest.fixture
def owner_client(owner):
    client = Client()
    client.force_login(owner)
    return client


@pytest.fixture
def other_client(other):
    client = Client()
    client.force_login(other)
    return client


@pytest.fixture
def project(owner):
    project = Project.objects.create(name='Проект', owner=owner)
    project.participants.add(owner)
    return project
