from http import HTTPStatus

import pytest
from django.urls import reverse

from projects.models import Project

pytestmark = pytest.mark.django_db


def test_root_redirects_to_list(client):
    response = client.get('/')
    assert response.url == reverse('projects:list')


def test_list_paginated_and_ordered(client, owner):
    for i in range(13):
        Project.objects.create(name=f'P{i}', owner=owner)
    response = client.get(reverse('projects:list'))
    page = response.context['page_obj']
    assert len(page.object_list) == 12
    assert page.object_list[0].name == 'P12'


def test_create_sets_owner_and_participant(owner_client, owner):
    response = owner_client.post(reverse('projects:create'), {
        'name': 'Новый', 'status': 'open',
    })
    project = Project.objects.get(name='Новый')
    assert response.url == reverse('projects:detail', args=(project.pk,))
    assert project.owner == owner
    assert owner in project.participants.all()


def test_edit_only_by_owner(other_client, owner_client, project):
    url = reverse('projects:edit', args=(project.pk,))
    assert other_client.get(url).status_code == HTTPStatus.NOT_FOUND
    response = owner_client.get(url)
    assert response.context['is_edit'] is True


def test_complete_project(owner_client, other_client, project):
    url = reverse('projects:complete', args=(project.pk,))
    assert other_client.post(url).status_code == HTTPStatus.NOT_FOUND
    response = owner_client.post(url)
    assert response.json() == {'status': 'ok', 'project_status': 'closed'}
    assert owner_client.post(url).status_code == HTTPStatus.NOT_FOUND


def test_toggle_participate(other_client, other, project):
    url = reverse('projects:toggle_participate', args=(project.pk,))
    assert other_client.post(url).json() == {'status': 'ok', 'participant': True}
    assert other in project.participants.all()
    assert other_client.post(url).json() == {'status': 'ok', 'participant': False}


def test_owner_cannot_leave(owner_client, project):
    url = reverse('projects:toggle_participate', args=(project.pk,))
    assert owner_client.post(url).status_code == HTTPStatus.BAD_REQUEST


def test_toggle_favorite(other_client, other, project):
    url = reverse('projects:toggle_favorite', args=(project.pk,))
    assert other_client.post(url).json() == {'status': 'ok', 'favorited': True}
    response = other_client.get(reverse('projects:favorites'))
    assert list(response.context['projects']) == [project]
    assert other_client.post(url).json() == {'status': 'ok', 'favorited': False}


@pytest.mark.parametrize('name', [
    'projects:toggle_favorite', 'projects:toggle_participate',
    'projects:complete',
])
def test_json_endpoints_anonymous(client, project, name):
    response = client.post(reverse(name, args=(project.pk,)))
    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_json_endpoints_get_not_allowed(owner_client, project):
    url = reverse('projects:toggle_favorite', args=(project.pk,))
    assert owner_client.get(url).status_code == HTTPStatus.METHOD_NOT_ALLOWED


@pytest.mark.parametrize('name, args', [
    ('projects:list', ()),
    ('projects:detail', ('pk',)),
    ('users:list', ()),
    ('users:detail', ('owner',)),
    ('users:login', ()),
    ('users:register', ()),
])
def test_public_pages_ok(client, project, owner, name, args):
    real_args = [project.pk if a == 'pk' else owner.pk for a in args]
    assert client.get(reverse(name, args=real_args)).status_code == HTTPStatus.OK


def test_list_queries_do_not_grow(owner_client, owner, django_assert_max_num_queries):
    for i in range(12):
        project = Project.objects.create(name=f'P{i}', owner=owner)
        project.participants.add(owner)
    with django_assert_max_num_queries(8):
        owner_client.get(reverse('projects:list'))


def test_create_button_hidden_for_anonymous(client, project):
    html = client.get(reverse('projects:list')).content.decode()
    assert 'class="black-button">+ Создать проект' not in html


def test_create_button_visible_for_user(owner_client, project):
    html = owner_client.get(reverse('projects:list')).content.decode()
    assert 'class="black-button">+ Создать проект' in html


@pytest.mark.parametrize('name', [
    'projects:toggle_favorite', 'projects:toggle_participate',
    'projects:complete',
])
def test_json_endpoints_not_found_is_json(owner_client, name):
    response = owner_client.post(reverse(name, args=(999,)))
    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response['Content-Type'] == 'application/json'
    assert response.json()['status'] == 'error'
