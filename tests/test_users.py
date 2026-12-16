from http import HTTPStatus

import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_avatar_generated_on_create(owner):
    assert owner.avatar
    assert owner.avatar.name.startswith('avatars/avatar_')


def test_register_redirects_to_login(client, django_user_model):
    response = client.post(reverse('users:register'), {
        'name': 'Анна', 'surname': 'Иванова',
        'email': 'Anna@Test.ru', 'password': 'secret',
    })
    assert response.status_code == HTTPStatus.FOUND
    assert response.url == reverse('users:login')
    user = django_user_model.objects.get(email='anna@test.ru')
    assert user.check_password('secret')


def test_register_duplicate_email(client, owner):
    response = client.post(reverse('users:register'), {
        'name': 'A', 'surname': 'B', 'email': owner.email, 'password': 'x',
    })
    assert response.status_code == HTTPStatus.OK
    assert response.context['form'].errors['email']


def test_login_and_logout(client, owner):
    response = client.post(
        reverse('users:login'), {'email': owner.email, 'password': 'pass'}
    )
    assert response.url == reverse('projects:list')
    assert client.session['_auth_user_id'] == str(owner.pk)
    client.get(reverse('users:logout'))
    assert '_auth_user_id' not in client.session


def test_login_wrong_password(client, owner):
    response = client.post(
        reverse('users:login'), {'email': owner.email, 'password': 'bad'}
    )
    assert 'Неверный email или пароль' in response.context['form'].non_field_errors()


@pytest.mark.parametrize('raw, expected', [
    ('89131234567', '+79131234567'),
    ('+79131234567', '+79131234567'),
    ('8 (913) 123-45-67', '+79131234567'),
])
def test_phone_normalized(owner_client, owner, raw, expected):
    owner_client.post(reverse('users:edit_profile'), {
        'name': 'Олег', 'surname': 'Тестов', 'phone': raw,
    })
    owner.refresh_from_db()
    assert owner.phone == expected


@pytest.mark.parametrize('phone', ['12345', '+19131234567', '891312345678'])
def test_phone_invalid_format(owner_client, phone):
    response = owner_client.post(reverse('users:edit_profile'), {
        'name': 'Олег', 'surname': 'Тестов', 'phone': phone,
    })
    assert response.context['form'].errors['phone']


def test_phone_unique_across_formats(owner_client, other):
    other.phone = '+79131234567'
    other.save()
    response = owner_client.post(reverse('users:edit_profile'), {
        'name': 'Олег', 'surname': 'Тестов', 'phone': '89131234567',
    })
    assert response.context['form'].errors['phone']


def test_github_url_must_be_github(owner_client):
    response = owner_client.post(reverse('users:edit_profile'), {
        'name': 'Олег', 'surname': 'Тестов',
        'github_url': 'https://gitlab.com/me',
    })
    assert response.context['form'].errors['github_url']


def test_edit_profile_redirects_to_profile(owner_client, owner):
    response = owner_client.post(reverse('users:edit_profile'), {
        'name': 'Новое', 'surname': 'Имя',
        'github_url': 'https://github.com/me',
    })
    assert response.url == reverse('users:detail', args=(owner.pk,))


def test_change_password(owner_client, owner):
    response = owner_client.post(reverse('users:change_password'), {
        'old_password': 'pass',
        'new_password1': 'new-pass-123',
        'new_password2': 'new-pass-123',
    })
    assert response.url == reverse('users:detail', args=(owner.pk,))
    owner.refresh_from_db()
    assert owner.check_password('new-pass-123')


@pytest.mark.parametrize('name', [
    'users:edit_profile', 'users:change_password', 'projects:favorites',
    'projects:create',
])
def test_pages_require_login(client, name):
    response = client.get(reverse(name))
    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(reverse('users:login'))


def test_user_list_filters(owner_client, owner, other, make_user, project):
    fan = make_user('fan@test.ru')
    fan.favorites.add(project)
    project.participants.add(other)
    url = reverse('users:list')

    def ids(filter_name):
        response = owner_client.get(url, {'filter': filter_name})
        return {u.pk for u in response.context['participants']}

    assert ids('interested-in-my-projects') == {fan.pk}
    assert ids('participants-of-my-projects') == {other.pk}
    assert ids('owners-of-favorite-projects') == set()
    owner.favorites.add(project)
    assert ids('owners-of-favorite-projects') == set()  # себя не показываем


def test_user_list_filter_ignored_for_anonymous(client, owner, other):
    response = client.get(reverse('users:list'), {'filter': 'participants-of-my-projects'})
    assert response.context['active_filter'] is None
    assert len(response.context['participants']) == 2


def test_blocked_user_cannot_login(client, owner):
    owner.is_active = False
    owner.save()
    response = client.post(
        reverse('users:login'), {'email': owner.email, 'password': 'pass'}
    )
    assert '_auth_user_id' not in client.session
    assert response.status_code == HTTPStatus.OK
