from urllib.parse import urlparse

from django.core.exceptions import ValidationError

GITHUB_HOSTS = ('github.com', 'www.github.com')


def validate_github_url(url):
    """Ссылка должна вести на github.com."""
    if url and urlparse(url).hostname not in GITHUB_HOSTS:
        raise ValidationError('Ссылка должна вести на github.com')
