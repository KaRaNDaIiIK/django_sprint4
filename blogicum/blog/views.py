from typing import Any, Dict

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count, Q, QuerySet # noqa: F401
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView, DeleteView, DetailView, FormView,
    ListView, UpdateView,
)

from blog.decorators import (
    add_author_to_form, add_to_context, send_post_email,
    success_message, success_url,
)
from blog.forms import CommentEditForm, CommentForm, PostForm
from blog.models import Category, Comment, Post
from blog.utils import (
    get_published_posts, send_comment_email,
)
from blogicum.settings import POSTS_PER_PAGE


class PaginatedListView(ListView):
    """Базовый класс для списков с пагинацией."""

    paginate_by = POSTS_PER_PAGE

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context


class IndexView(PaginatedListView):
    """Главная страница с пагинацией."""

    template_name = 'blog/index.html'

    def get_queryset(self) -> QuerySet[Post]:
        """Возвращаем посты с аннотацией количества комментариев."""
        return Post.published.with_comments()


class AuthorRequiredMixin(UserPassesTestMixin):
    """Универсальный миксин для проверки авторства."""

    def test_func(self) -> bool:
        """Проверяет, является ли пользователь автором объекта."""
        obj = self.get_object()
        return obj.author == self.request.user

    def handle_no_permission(self) -> HttpResponse:
        """Обрабатывает случай отсутствия прав доступа."""
        messages.error(
            self.request, 'У вас нет прав для выполнения этого действия.')
        obj = self.get_object()

        if isinstance(obj, Comment):
            return redirect('blog:post_detail', pk=obj.post.id)
        elif isinstance(obj, Post):
            return redirect('blog:post_detail', pk=obj.id)
        else:
            return redirect('blog:index')


# Блок постов


class PostDetailView(DetailView):
    """Детальная страница поста."""

    template_name = 'blog/detail.html'
    context_object_name = 'post'

    def get_queryset(self) -> QuerySet[Post]:
        """Возвращает queryset с учетом прав доступа."""
        if self.request.user.is_authenticated:
            user_posts = Post.objects.filter(author=self.request.user)
            published_posts = get_published_posts()
            return (user_posts | published_posts).distinct()
        else:
            # Для анонимных пользователей только опубликованные посты
            return get_published_posts()

    @add_to_context(
        form=lambda self: CommentForm(),
        comments=lambda self: self.object.comments.filter(is_published=True)
    )
    def get_context_data(self, **kwargs: Any) -> Dict[str, Any]:
        """
        Добавляет форму комментария и список комментариев
        в контекст шаблона.
        """
        return super().get_context_data(**kwargs)


class PostCreateView(LoginRequiredMixin, CreateView):
    """Страница создания поста."""

    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'
    is_create_view = True

    @add_author_to_form
    @send_post_email
    @success_message("Публикация успешно создана!")
    def form_valid(self, form: PostForm) -> HttpResponse:
        return super().form_valid(form)

    @success_url('users:profile', username='request.user.username')
    def get_success_url(self) -> str:
        return super().get_success_url()


class PostUpdateView(LoginRequiredMixin, AuthorRequiredMixin, UpdateView):
    """Страница редактирования поста."""

    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'
    context_object_name = 'post'

    @success_message("Публикация успешно обновлена!")
    def form_valid(self, form: PostForm) -> HttpResponse:
        return super().form_valid(form)

    @success_url('blog:post_detail', pk='object.id')
    def get_success_url(self) -> str:
        return super().get_success_url()


class PostDeleteView(LoginRequiredMixin, AuthorRequiredMixin, DeleteView):
    """Удаление поста с подтверждением через шаблон создания."""

    model = Post
    template_name = 'blog/create.html'

    @add_to_context(
        form=lambda self: PostForm(instance=self.object)
        if self.request.method == 'GET'
        else None
    )
    def get_context_data(self, **kwargs: Any) -> Dict[str, Any]:
        """Добавляем форму в контекст только для GET запросов."""
        return super().get_context_data(**kwargs)

    @success_message("Публикация успешно удалена!")
    def form_valid(self, form):
        """Обрабатывает успешное подтверждение удаления."""
        success_url = self.get_success_url()
        self.object.delete()
        return redirect(success_url)

    @success_url('users:profile', username='request.user.username')
    def get_success_url(self):
        """Перенаправляем на профиль пользователя после удаления."""
        return super().get_success_url()


class CategoryPostsView(ListView):
    """Посты категории с пагинацией."""

    template_name = 'blog/category.html'
    paginate_by = None
    context_object_name = 'page_obj'

    def get_queryset(self) -> QuerySet[Post]:
        """Возвращает опубликованные посты категории."""
        category = get_object_or_404(
            Category, slug=self.kwargs['category_slug'], is_published=True
        )
        return Post.published.with_comments().filter(category=category)

    @add_to_context(
        category=lambda self: get_object_or_404(
            Category, slug=self.kwargs['category_slug'], is_published=True
        )
    )
    def get_context_data(self, **kwargs: Any) -> Dict[str, Any]:
        """Добавляет объект категории в контекст шаблона."""
        return super().get_context_data(**kwargs)

# Блок коментариев


class CommentCreateView(LoginRequiredMixin, FormView):
    """Страница добавления комментария."""

    form_class = CommentForm
    template_name = 'blog/comment.html'

    @success_message("Комментарий успешно добавлен!")
    def form_valid(self, form: CommentForm) -> HttpResponse:
        # Создаем комментарий вручную
        comment = Comment.objects.create(
            post_id=self.kwargs['post_id'],
            author=self.request.user,
            text=form.cleaned_data['text']
        )
        send_comment_email(comment, self.request)
        return super().form_valid(form)

    @success_url('blog:post_detail', pk='kwargs.post_id')
    def get_success_url(self) -> str:
        """Перенаправляем на страницу поста."""
        return super().get_success_url()


class CommentUpdateView(LoginRequiredMixin, AuthorRequiredMixin, UpdateView):
    """Страница редактирования комментария."""

    model = Comment
    form_class = CommentEditForm
    template_name = 'blog/comment.html'
    context_object_name = 'comment'

    @add_to_context(is_edit=True)
    def get_context_data(self, **kwargs: Any) -> Dict[str, Any]:
        """Добавляем флаг редактирования в контекст."""
        return super().get_context_data(**kwargs)

    @success_message("Комментарий успешно обновлен!")
    def form_valid(self, form: CommentEditForm) -> HttpResponse:
        """Обрабатываем успешное редактирование."""
        return super().form_valid(form)

    @success_url('blog:post_detail', pk='object.post.id')
    def get_success_url(self) -> str:
        """Перенаправляем на страницу поста после редактирования."""
        return super().get_success_url()


class CommentDeleteView(LoginRequiredMixin, AuthorRequiredMixin, DeleteView):
    """Удаление комментария с подтверждением через шаблон комментария."""

    model = Comment
    template_name = 'blog/comment.html'
    context_object_name = 'comment'

    @success_url('blog:post_detail', pk='object.post.id')
    def get_success_url(self) -> str:
        """Перенаправляем на страницу поста после удаления."""
        return super().get_success_url()
