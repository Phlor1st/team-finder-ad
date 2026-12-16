from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import PasswordChangeView
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView,
    DetailView,
    FormView,
    ListView,
    UpdateView,
)

from core.mixins import QueryPrefixMixin
from users.constants import (
    FILTER_INTERESTED_IN_MINE,
    FILTER_OWNERS_OF_FAVORITES,
    FILTER_OWNERS_OF_PARTICIPATING,
    FILTER_PARTICIPANTS_OF_MINE,
    USERS_PER_PAGE,
)
from users.forms import LoginForm, ProfileForm, RegisterForm

User = get_user_model()

USER_FILTERS = {
    FILTER_OWNERS_OF_FAVORITES: lambda me: {
        'owned_projects__interested_users': me,
    },
    FILTER_OWNERS_OF_PARTICIPATING: lambda me: {
        'owned_projects__participants': me,
    },
    FILTER_INTERESTED_IN_MINE: lambda me: {'favorites__owner': me},
    FILTER_PARTICIPANTS_OF_MINE: lambda me: {
        'participated_projects__owner': me,
    },
}


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('users:login')


class LoginView(FormView):
    form_class = LoginForm
    template_name = 'users/login.html'
    success_url = reverse_lazy('projects:list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['request'] = self.request
        return kwargs

    def form_valid(self, form):
        login(self.request, form.user)
        return super().form_valid(form)


def logout_view(request):
    logout(request)
    return redirect('projects:list')


class UserDetailView(DetailView):
    model = User
    template_name = 'users/user-details.html'
    context_object_name = 'user'

    def get_queryset(self):
        return User.objects.prefetch_related('owned_projects__participants')


class ProfileEditView(LoginRequiredMixin, UpdateView):
    form_class = ProfileForm
    template_name = 'users/edit_profile.html'

    def get_object(self, queryset=None):
        # Отдельный экземпляр: невалидная форма не испортит request.user в шапке.
        return User.objects.get(pk=self.request.user.pk)

    def get_success_url(self):
        return reverse('users:detail', args=(self.request.user.pk,))


class ChangePasswordView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'users/change_password.html'

    def get_success_url(self):
        return reverse('users:detail', args=(self.request.user.pk,))


class UserListView(QueryPrefixMixin, ListView):
    template_name = 'users/participants.html'
    context_object_name = 'participants'
    paginate_by = USERS_PER_PAGE

    def get_active_filter(self):
        active_filter = self.request.GET.get('filter')
        if self.request.user.is_authenticated and active_filter in USER_FILTERS:
            return active_filter
        return None

    def get_queryset(self):
        queryset = User.objects.filter(is_active=True)
        active_filter = self.get_active_filter()
        if active_filter:
            me = self.request.user
            # Себя не показываем: автор всегда участник своего проекта.
            queryset = (
                queryset.filter(**USER_FILTERS[active_filter](me))
                .exclude(pk=me.pk)
                .distinct()
            )
        return queryset.order_by('-date_joined')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['active_filter'] = self.get_active_filter()
        return context
