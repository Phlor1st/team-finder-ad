from functools import wraps
from http import HTTPStatus

from django.http import JsonResponse


def json_login_required(view_func):
    """Аналог login_required для AJAX: аноним получает JSON 401, а не редирект."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse(
                {'status': 'error', 'detail': 'Требуется авторизация'},
                status=HTTPStatus.UNAUTHORIZED,
            )
        return view_func(request, *args, **kwargs)

    return wrapper
