class QueryPrefixMixin:
    """Передаёт в шаблон GET-параметры без page, чтобы пагинация их сохраняла."""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET.copy()
        params.pop('page', None)
        context['query_prefix'] = f'{params.urlencode()}&' if params else ''
        return context
