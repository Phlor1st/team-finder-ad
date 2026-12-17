from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import prefetch_related_objects
from django.urls import reverse

from projects.forms import ProjectForm


class FavoritesPrefetchMixin:
    """Шаблоны проверяют `project in user.favorites.all` для каждой карточки.

    Кэшируем избранное текущего пользователя один раз, иначе это
    дополнительный SQL-запрос на каждую карточку.
    """

    def get_context_data(self, **kwargs):
        if self.request.user.is_authenticated:
            prefetch_related_objects([self.request.user], 'favorites')
        return super().get_context_data(**kwargs)


class ProjectFormMixin(LoginRequiredMixin):
    form_class = ProjectForm
    template_name = 'projects/create-project.html'
    is_edit = False

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit'] = self.is_edit
        return context

    def get_success_url(self):
        return reverse('projects:detail', args=(self.object.pk,))
