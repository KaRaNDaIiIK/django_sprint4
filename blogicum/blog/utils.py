from django.core.mail import send_mail
from django.conf import settings
from django.db import models
from django.utils import timezone


def get_published_posts():
    """Возвращает queryset опубликованных постов."""
    from blog.models import Post
    return Post.objects.filter(
        is_published=True,
        category__is_published=True
    ).filter(
        models.Q(pub_date__lte=timezone.now()) | models.Q(
            pub_date__isnull=True)
    ).select_related('category', 'location', 'author').order_by('-pub_date')


def trim_text(text: str, max_len: int) -> str:
    """Обрезает текст до указанного лимита символов."""
    return text[:max_len] + ('...' if len(text) > max_len else '')


def send_comment_email(comment, request):
    """
    Отправляет email автору поста при новом комментарии.
    Не отправляет если автор комментирует свой пост или email отсутствует.
    """
    try:
        post = comment.post

        # Проверяем условия отправки
        if post.author == request.user:
            return  # Не отправляем себе

        if not post.author.email or not post.author.email.strip():
            return  # Пропускаем если email пустой

        subject = f'Новый комментарий к вашему посту "{post.title}"'
        message = f'''
Здравствуйте, {post.author.username}!

Пользователь {request.user.username} оставил комментарий к вашему посту "{
    post.title
    }":

{comment.text}

Ссылка на пост: http://127.0.0.1:8000/posts/{post.id}/

С уважением,
Команда Blogicum
'''

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[post.author.email],
            fail_silently=False,
        )

    except Exception as e:
        # Логируем ошибку, но не прерываем выполнение
        print(f"Ошибка отправки email для комментария: {e}")


def send_post_publication(post):
    """
    Отправляет уведомление автору о публикации поста.
    """
    try:
        # Проверяем что у автора есть email
        if not post.author.email or not post.author.email.strip():
            return

        subject = f'Ваш пост "{post.title}" опубликован'
        message = f'''
Здравствуйте, {post.author.username}!

Ваш пост "{post.title}" успешно опубликован.

Ссылка на пост: http://127.0.0.1:8000/posts/{post.id}/

С уважением,
Команда Blogicum
'''

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[post.author.email],
            fail_silently=False,
        )

    except Exception as e:
        print(f"Ошибка отправки уведомления о публикации: {e}")
