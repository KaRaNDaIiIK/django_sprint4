from django.views.generic.base import TemplateView
from django.shortcuts import render, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.http import HttpResponseForbidden

from blog.utils import get_published_posts

User = get_user_model()

class SignUpView(CreateView):
    """View для регистрации пользователя."""
    template_name = 'users/signup.html'
    success_url = reverse_lazy('blog:index')


@login_required
def profile(request, username):
    """View для страницы профиля пользователя."""
    user = get_object_or_404(User, username=username)
    posts = get_published_posts().filter(author=user)

    context = {
        'profile_user': user,
        'post_list': posts,
    }
    return render(request, 'users/profile.html', context)


class AboutView(TemplateView):
    """Класс-представление для страницы 'О проекте'."""

    template_name = 'pages/about.html'


class RulesView(TemplateView):
    """Класс-представление для страницы 'Наши правила'."""

    template_name = 'pages/rules.html'


def page_not_found(request, exception):
    # функция-представления для страницы 'Ошибка 404'
    return render(request, 'pages/404.html', status=404)


def server_error(request):
    # функция-представления для страницы 'Ошибка 500'
    return render(request, 'pages/500.html', status=500)


def csrf_failure(request, reason=""):
    # функция-представления для страницы 'Ошибка 403'
    return render(request, 'pages/403csrf.html', status=403)
