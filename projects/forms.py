from django import forms

from projects.models import Project


class ProjectForm(forms.ModelForm):
    github_url = forms.URLField(
        label='GitHub', required=False, assume_scheme='https'
    )

    class Meta:
        model = Project
        fields = ('name', 'description', 'github_url', 'status')
