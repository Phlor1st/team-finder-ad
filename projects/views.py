from http import HTTPStatus

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import prefetch_related_objects
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from core.decorators import json_login_required
from core.mixins import QueryPrefixMixin
from projects.constants import PROJECTS_PER_PAGE
from projects.forms import ProjectForm
from projects.models import Project


class FavoritesPrefetchMixin:
    """Шаблоны проверяют `project in user.favorites.all` для каждой карточки.

    Кэшируем избранное текущего пользователя один раз, иначе это
    дополнительный SQL-запрос на каждую карточку.
    """

    def get_context_data(self, **kwargs):
        if self.request.user.is_authenticated:
            prefetch_related_objects([self.request.user], 'favorites')
        return super().get_context_data(**kwargs)


def projects_with_relations():
    return Project.objects.select_related('owner').prefetch_related(
        'participants'
    )


class ProjectListView(FavoritesPrefetchMixin, QueryPrefixMixin, ListView):
    template_name = 'projects/project_list.html'
    context_object_name = 'projects'
    paginate_by = PROJECTS_PER_PAGE

    def get_queryset(self):
        return projects_with_relations()


class FavoriteProjectsView(
    LoginRequiredMixin, FavoritesPrefetchMixin, ListView
):
    template_name = 'projects/favorite_projects.html'
    context_object_name = 'projects'

    def get_queryset(self):
        return projects_with_relations().filter(
            interested_users=self.request.user
        )


class ProjectDetailView(FavoritesPrefetchMixin, DetailView):
    template_name = 'projects/project-details.html'
    context_object_name = 'project'

    def get_queryset(self):
        return projects_with_relations()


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


class ProjectCreateView(ProjectFormMixin, CreateView):

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        self.object.participants.add(self.request.user)
        return response


class ProjectUpdateView(ProjectFormMixin, UpdateView):
    is_edit = True

    def get_queryset(self):
        # Чужой проект отдаёт 404: не раскрываем, что он вообще есть.
        return Project.objects.filter(owner=self.request.user)


@require_POST
@json_login_required
def toggle_favorite(request, pk):
    project = get_object_or_404(Project, pk=pk)
    favorites = request.user.favorites
    favorited = not favorites.filter(pk=project.pk).exists()
    if favorited:
        favorites.add(project)
    else:
        favorites.remove(project)
    return JsonResponse({'status': 'ok', 'favorited': favorited})


@require_POST
@json_login_required
def complete_project(request, pk):
    project = get_object_or_404(
        Project, pk=pk, owner=request.user, status=Project.Status.OPEN
    )
    project.status = Project.Status.CLOSED
    project.save(update_fields=('status',))
    return JsonResponse(
        {'status': 'ok', 'project_status': Project.Status.CLOSED}
    )


@require_POST
@json_login_required
def toggle_participate(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id == request.user.pk:
        return JsonResponse(
            {'status': 'error', 'detail': 'Автор не может покинуть проект'},
            status=HTTPStatus.BAD_REQUEST,
        )
    is_participant = project.participants.filter(pk=request.user.pk).exists()
    if is_participant:
        project.participants.remove(request.user)
    elif project.status == Project.Status.CLOSED:
        return JsonResponse(
            {'status': 'error', 'detail': 'Проект завершён'},
            status=HTTPStatus.BAD_REQUEST,
        )
    else:
        project.participants.add(request.user)
    return JsonResponse({'status': 'ok', 'participant': not is_participant})
