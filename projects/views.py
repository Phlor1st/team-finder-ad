from http import HTTPStatus

from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from core.decorators import json_login_required
from core.mixins import QueryPrefixMixin
from projects.constants import PROJECTS_PER_PAGE
from projects.mixins import FavoritesPrefetchMixin, ProjectFormMixin
from projects.models import Project


def with_relations(queryset):
    return queryset.select_related('owner').prefetch_related('participants')


def project_not_found():
    return JsonResponse(
        {'status': 'error', 'detail': 'Проект не найден'},
        status=HTTPStatus.NOT_FOUND,
    )


class ProjectListView(FavoritesPrefetchMixin, QueryPrefixMixin, ListView):
    template_name = 'projects/project_list.html'
    context_object_name = 'projects'
    paginate_by = PROJECTS_PER_PAGE

    def get_queryset(self):
        return with_relations(Project.objects.all())


class FavoriteProjectsView(
    LoginRequiredMixin, FavoritesPrefetchMixin, ListView
):
    template_name = 'projects/favorite_projects.html'
    context_object_name = 'projects'

    def get_queryset(self):
        return with_relations(self.request.user.favorites.all())


class ProjectDetailView(FavoritesPrefetchMixin, DetailView):
    template_name = 'projects/project-details.html'
    context_object_name = 'project'

    def get_queryset(self):
        return with_relations(Project.objects.all())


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
        return self.request.user.owned_projects.all()


@require_POST
@json_login_required
def toggle_favorite(request, pk):
    project = Project.objects.filter(pk=pk).first()
    if project is None:
        return project_not_found()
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
    project = request.user.owned_projects.filter(
        pk=pk, status=Project.Status.OPEN
    ).first()
    if project is None:
        return project_not_found()
    project.status = Project.Status.CLOSED
    project.save(update_fields=('status',))
    return JsonResponse(
        {'status': 'ok', 'project_status': Project.Status.CLOSED}
    )


@require_POST
@json_login_required
def toggle_participate(request, pk):
    project = Project.objects.filter(pk=pk).first()
    if project is None:
        return project_not_found()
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
