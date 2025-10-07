from django.urls import path

from users.views import ProfileUpdateView, profile
from .views import (
    # Основные страницы
    IndexView, CategoryPostsView,
    # Посты
    PostDetailView, PostCreateView, PostUpdateView, PostDeleteView,
    # Комментарии
    CommentCreateView, CommentUpdateView, CommentDeleteView
)

app_name = 'blog'

urlpatterns = [
    path('', IndexView.as_view(),
         name='index'
         ),
    path('posts/<int:pk>/',
         PostDetailView.as_view(),
         name='post_detail'
         ),
    path(
        'posts/<int:pk>/delete/',
        PostDeleteView.as_view(),
        name='delete_post'
    ),
    path('posts/<int:pk>/edit/',
         PostUpdateView.as_view(),
         name='edit_post'),
    path(
        'posts/<int:post_id>/comment/',
        CommentCreateView.as_view(),
        name='add_comment'
    ),
    path(
        'posts/<int:post_id>/delete_comment/<int:pk>/',
        CommentDeleteView.as_view(),
        name='delete_comment'
    ),
    path(
        'posts/<int:post_id>/edit_comment/<int:pk>/',
        CommentUpdateView.as_view(),
        name='edit_comment'
    ),
    path(
        'category/<slug:category_slug>/',
        CategoryPostsView.as_view(),
        name='category_posts'
    ),
    path('profile/<str:username>/',
         profile,
         name='profile'
         ),
    path('edit_profile/',
         ProfileUpdateView.as_view(),
         name='edit_profile'
         ),
    path('create/',
         PostCreateView.as_view(),
         name='create_post'
         ),
]
