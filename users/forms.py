import re

from django import forms
from django.contrib.auth import authenticate, get_user_model

from users.constants import PHONE_PATTERN, PHONE_PREFIX

User = get_user_model()


def normalize_email(email):
    return email.strip().lower()


class RegisterForm(forms.ModelForm):
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ('name', 'surname', 'email', 'password')

    def clean_email(self):
        email = normalize_email(self.cleaned_data['email'])
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                'Пользователь с таким email уже зарегистрирован'
            )
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    email = forms.EmailField(label='Email')
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)

    error_messages = {'invalid_login': 'Неверный email или пароль'}

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')
        if email and password:
            self.user = authenticate(
                self.request,
                email=normalize_email(email),
                password=password,
            )
            if self.user is None:
                raise forms.ValidationError(
                    self.error_messages['invalid_login']
                )
        return cleaned_data


class ProfileForm(forms.ModelForm):
    # Шире модели, чтобы принять номер с пробелами и скобками и нормализовать.
    phone = forms.CharField(label='Телефон', max_length=20, required=False)
    github_url = forms.URLField(
        label='GitHub', required=False, assume_scheme='https'
    )

    class Meta:
        model = User
        fields = ('name', 'surname', 'avatar', 'about', 'phone', 'github_url')
        widgets = {'avatar': forms.FileInput}

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not phone:
            return None
        phone = re.sub(r'[\s()-]', '', phone)
        if not re.fullmatch(PHONE_PATTERN, phone):
            raise forms.ValidationError(
                'Номер должен быть в формате 8XXXXXXXXXX или +7XXXXXXXXXX'
            )
        phone = PHONE_PREFIX + phone[-10:]
        if (
            User.objects.filter(phone=phone)
            .exclude(pk=self.instance.pk)
            .exists()
        ):
            raise forms.ValidationError(
                'Этот номер уже указан у другого пользователя'
            )
        return phone
