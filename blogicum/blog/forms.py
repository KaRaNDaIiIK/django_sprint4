from django import forms
from blog.models import Post, Category, Location, Comment
from blogicum.settings import MAX_TITLE_LEN


class CommentForm(forms.Form):
    """Форма для комментария."""

    text = forms.CharField(  # ← Убедитесь что поле называется 'text'
        widget=forms.Textarea(attrs={
            'rows': 4,
            'class': 'form-control',
            'placeholder': 'Введите ваш комментарий...'
        }),
        label='Текст комментария'
    )

    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control',
                'placeholder': 'Введите ваш комментарий...'
            })
        }
        labels = {
            'text': 'Текст комментария'
        }


class CommentEditForm(forms.ModelForm):
    """Форма для редактирования комментария."""

    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control'
            })
        }
        labels = {
            'text': 'Редактировать комментарий'
        }


class PostForm(forms.ModelForm):
    """Форма для создания поста."""

    class Meta:
        model = Post
        fields = ['title', 'text', 'image', 'pub_date', 'category', 'location']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите заголовок публикации'
            }),
            'text': forms.Textarea(attrs={
                'rows': 6,
                'class': 'form-control',
                'placeholder': 'Введите текст публикации...'
            }),
            'pub_date': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-control'
            }),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'location': forms.Select(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control'})
        }
        help_texts = {
            'title': f'Публикация, не более {MAX_TITLE_LEN} символов',
            'pub_date': (
                'Если установить дату и время в будущем — можно делать '
                'отложенные публикации.'
                'Оставьте пустым для немедленной публикации.'
            ),
        }

    def clean(self):
        """Устанавливаем pub_date по умолчанию если не указан."""
        cleaned_data = super().clean()
        if not cleaned_data.get('pub_date'):
            from django.utils import timezone
            cleaned_data['pub_date'] = timezone.now()
        return cleaned_data

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Фильтруем только опубликованные категории и локации
        self.fields['category'].queryset = Category.objects.filter(
            is_published=True
        )
        self.fields['location'].queryset = Location.objects.filter(
            is_published=True
        )
