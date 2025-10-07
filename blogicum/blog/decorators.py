from functools import wraps
from typing import Callable
from django.contrib import messages
from django.http import HttpResponse
from functools import wraps
from django.urls import reverse_lazy
from typing import Callable, Any, Dict


def add_author_to_form(view_method: Callable) -> Callable:
    """Декоратор для добавления автора к форме при создании поста."""
    @wraps(view_method)
    def wrapper(self, form):
        if hasattr(self, 'is_create_view') and self.is_create_view:
            form.instance.author = self.request.user
        return view_method(self, form)
    return wrapper


def success_message(message: str) -> Callable:
    """Декоратор для добавления сообщения об успехе."""
    def decorator(view_method: Callable) -> Callable:
        @wraps(view_method)
        def wrapper(self, *args, **kwargs):
            response = view_method(self, *args, **kwargs)
            if hasattr(self, 'request'):
                messages.success(self.request, message)
            return response
        return wrapper
    return decorator


def add_to_context(**extra_context_items):
    """Декоратор для добавления данных в контекст шаблона."""
    def decorator(method: Callable) -> Callable:
        @wraps(method)
        def wrapper(self, **kwargs) -> Dict[str, Any]:
            context = method(self, **kwargs)

            # Динамически вычисляем значения если они callable
            computed_context = {}
            for key, value in extra_context_items.items():
                if callable(value):
                    computed_context[key] = value(self)
                else:
                    computed_context[key] = value

            context.update(computed_context)
            return context
        return wrapper
    return decorator


def success_url(url_name: str, **url_kwargs):
    """Декоратор для установки URL перенаправления."""
    def decorator(method: Callable) -> Callable:
        @wraps(method)
        def wrapper(self) -> str:
            computed_kwargs = {}
            for key, value_template in url_kwargs.items():
                # Поддерживаем шаблоны типа 'request.user.username'
                if '.' in value_template:
                    obj = self
                    for attr in value_template.split('.'):
                        obj = getattr(obj, attr)
                    computed_kwargs[key] = obj
                else:
                    computed_kwargs[key] = getattr(self, value_template)

            return reverse_lazy(url_name, kwargs=computed_kwargs)
        return wrapper
    return decorator


def send_post_email(view_method: Callable) -> Callable:
    """Декоратор для отправки email при создании поста."""
    @wraps(view_method)
    def wrapper(self, form) -> HttpResponse:
        response = view_method(self, form)
        if hasattr(self, 'is_create_view') and self.is_create_view:
            try:
                from blog.utils import send_post_publication
                send_post_publication(self.object)
            except Exception as e:
                print(f"Email error: {e}")
        return response
    return wrapper
