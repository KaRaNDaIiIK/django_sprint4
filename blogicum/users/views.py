from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.messages.views import SuccessMessageMixin
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView

from blog.models import Post
from blog.utils import get_published_posts
from blogicum.settings import POSTS_PER_PAGE
from .forms import CustomUserChangeForm

User = get_user_model()


class RegistrationView(CreateView):
    """View для регистрации пользователя."""

    form_class = UserCreationForm
    template_name = 'registration/registration_form.html'
    success_url = reverse_lazy('blog:index')


@login_required
def profile(request, username) -> HttpResponse:
    """View для страницы профиля пользователя."""
    user = get_object_or_404(User, username=username)

    # Если пользователь смотрит свой профиль - показываем все посты
    # Если чужой профиль - только опубликованные
    if request.user == user:
        posts = Post.objects.filter(author=user)
    else:
        posts = get_published_posts().filter(author=user)

    # Добавляем аннотацию количества комментариев
    posts = posts.annotate(
        comment_count=Count('comments', filter=Q(comments__is_published=True))
    )

    # Добавляем пагинацию
    paginator = Paginator(posts, POSTS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'profile': user,
        'page_obj': page_obj,
    }
    return render(request, 'blog/profile.html', context)


class ProfileUpdateView(SuccessMessageMixin, UpdateView):
    """View для редактирования профиля."""

    model = User
    form_class = CustomUserChangeForm
    template_name = 'blog/user.html'
    success_message = "Профиль успешно обновлен"

    def get_object(self, queryset=None):
        """Получение объекта пользователя для редактирования."""
        return self.request.user

    def get_success_url(self) -> str:
        """Получение URL для перенаправления после успешного обновления."""
        return reverse_lazy(
            'users:profile', kwargs={'username': self.request.user.username}
        )
