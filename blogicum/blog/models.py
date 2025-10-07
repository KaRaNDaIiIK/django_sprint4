from typing import TYPE_CHECKING

from django.contrib.auth import get_user_model
from django.core.validators import FileExtensionValidator
from django.db import models
from django.db.models import Count, Q, QuerySet
from django.utils import timezone

from blog.utils import trim_text
from blogicum.settings import MAX_TITLE_LEN, MAX_STR_LEN


if TYPE_CHECKING:
    from django.contrib.auth.models import AbstractUser  # noqa

User = get_user_model()


class TitleMixin:
    """Миксин для моделей с полем title."""

    if TYPE_CHECKING:
        title: str

    class Meta:
        abstract = True

    def __str__(self) -> str:
        """Возвращает обрезанный заголовок для строкового представления."""
        return trim_text(self.title, MAX_STR_LEN)


class PublishedModel(models.Model):
    """
    Абстрактная модель.
    Добавляет флаг публикации и дату создания.
    """

    is_published = models.BooleanField(
        'Опубликовано',
        default=True,
        null=False,
        help_text='Снимите галочку, чтобы скрыть публикацию.'
    )

    created_at = models.DateTimeField(
        'Добавлено',
        auto_now_add=True,
        editable=False,
        null=False,
        db_index=True
    )

    class Meta:
        abstract = True


class Category(PublishedModel, TitleMixin):
    """Модель категории"""

    title = models.CharField(
        max_length=MAX_TITLE_LEN,
        verbose_name='Заголовок',
        null=False,
        help_text=(
            f'Тематическая категория, не более {MAX_TITLE_LEN} символов'
        )
    )
    description = models.TextField('Описание', blank=False)
    slug = models.SlugField(
        unique=True,
        verbose_name='Идентификатор',
        null=False,
        db_index=True,
        help_text=(
            'Идентификатор страницы для URL; разрешены символы латиницы, '
            'цифры, дефис и подчёркивание.'
        )
    )

    class Meta:
        verbose_name = 'категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.title


class Location(PublishedModel):
    """Модель локации."""

    name = models.CharField(
        max_length=MAX_TITLE_LEN,
        verbose_name='Название места',
        null=False,
        help_text=(f'Географическая метка, не более {MAX_TITLE_LEN} символов')
    )

    def __str__(self):
        """Возвращает обрезанное название места для строкового образа."""
        return trim_text(self.name, MAX_STR_LEN)

    class Meta:
        verbose_name = 'местоположение'
        verbose_name_plural = 'Местоположения'


class PostManager(models.Manager):
    """Кастомный менеджер для модели Post."""

    def with_comments(self) -> 'QuerySet[Post]':
        """Возвращает опубликованные посты с количеством комментариев."""
        return self.get_queryset().filter(
            is_published=True,
            category__is_published=True
        ).filter(
            models.Q(
                pub_date__lte=timezone.now()) | models.Q(pub_date__isnull=True
                                                         )
        ).select_related('category', 'location', 'author').annotate(
            comment_count=Count(
                'comments', filter=Q(comments__is_published=True)
            )
        ).order_by('-pub_date')


class Post(PublishedModel, TitleMixin):
    """Модель поста."""

    title = models.CharField(
        max_length=MAX_TITLE_LEN,
        verbose_name='Заголовок',
        help_text=(f'Публикация, не более {MAX_TITLE_LEN} символов'),
    )
    text = models.TextField('Текст', null=False)
    pub_date = models.DateTimeField(
        verbose_name='Дата и время публикации',
        null=False,
        blank=True,
        default=timezone.now,
        help_text=('Если установить дату и время в будущем — '
                   'можно делать отложенные публикации.'
                   )
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='author_posts',
        verbose_name='Автор публикации',
        null=False
    )

    location = models.ForeignKey(
        Location,
        on_delete=models.SET_NULL,
        related_name='posts',
        verbose_name='Местоположение',
        null=True
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        verbose_name='Категория',
        related_name='category_posts',
        null=True
    )
    image = models.ImageField(
        'Изображение',
        upload_to='posts_images/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=[
            'jpg', 'jpeg', 'png'
        ])]
    )

    objects = PostManager()
    published = PostManager()

    def save(self, *args, **kwargs):
        """Устанавливает текущую дату, если pub_date не указан."""
        if not self.pub_date:
            self.pub_date = timezone.now()
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'публикация'
        verbose_name_plural = 'Публикации'
        ordering = ['-pub_date']


class Comment(PublishedModel):
    """Модель комментария."""

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Публикация'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Автор комментария'
    )
    text = models.TextField('Текст комментария')
    created_at = models.DateTimeField('Добавлено', auto_now_add=True)

    class Meta:
        verbose_name = 'комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ['created_at']

    def __str__(self) -> str:
        return trim_text(self.text, MAX_STR_LEN)
