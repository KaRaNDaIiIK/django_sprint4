from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.messages.views import SuccessMessageMixin
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView

from blog.models import Post
from blog.utils import get_published_posts
from blogicum.settings import POSTS_PER_PAGE
from .forms import CustomUserChangeForm

User = get_user_model()


class RegistrationView(CreateView):
    """Регистрация нового пользователя."""
    
    form_class = UserCreationForm
    template_name = 'registration/registration_form.html'
    success_url = reverse_lazy('blog:index')


@login_required
def profile(request: object, username: str) -> object:
    """
    Отображение профиля пользователя.
    """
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

    # Пагинация
    paginator = Paginator(posts, POSTS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'profile': user,
        'page_obj': page_obj,
    }
    return render(request, 'blog/profile.html', context)


class ProfileUpdateView(SuccessMessageMixin, UpdateView):
    """Редактирование профиля текущего пользователя."""
    
    model = User
    form_class = CustomUserChangeForm
    template_name = 'blog/user.html'
    success_message = "Профиль успешно обновлен"

    def get_object(self, queryset=None) -> User:
        """
        Получение объекта пользователя для редактирования.
        
        Returns:
            Текущий аутентифицированный пользователь
        """
        return self.request.user

    def get_success_url(self) -> str:
        """
        Получение URL для перенаправления после успешного обновления.
        
        Returns:
            URL страницы профиля пользователя
        """
        return reverse_lazy(
            'users:profile', 
            kwargs={'username': self.request.user.username}
        )