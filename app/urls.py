from django.urls import path
from .views import *


urlpatterns = [
    path('', home_view, name='home'),

    path('register/', register_view, name='register'),
    path('verify/<uuid:token>/', verify_email_view, name='verify'),
    path('login/', login_email_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('logged-out/', logout_page_view, name='logout_page'),

    path('reset/', reset_request_view, name='reset_request'),
    path('reset/<uuid:token>/', reset_confirm_view, name='reset_confirm'),
    path('change-password/', change_password_view, name='change_password'),

    path('profile/', profile_view, name='profile'),
    
    path('statistics/', statistics_view, name='statistics'),

    path('categories/', category_list_view, name='category_list'),
    path('categories/create/', category_create_view, name='category_create'),
    path('categories/<int:pk>/', category_detail_view, name='category_detail'),
    path('categories/<int:pk>/update/', category_update_view, name='category_update'),
    path('categories/<int:pk>/delete/', category_delete_view, name='category_delete'),
    
    path('authors/', author_list_view, name='author_list'),
    path('authors/create/', author_create_view, name='author_create'),
    path('authors/<int:pk>/', author_detail, name='author_detail'),
    path('authors/<int:pk>/update/', author_update_view, name='author_update'),
    path('authors/<int:pk>/delete/', author_delete_view, name='author_delete'),
    
    path('books/', book_list_view, name='book_list'),
    path('books/create/', book_create_view, name='book_create'),
    path('books/<int:pk>/', book_detail_view, name='book_detail'),
    path('books/<int:pk>/update/', book_update_view, name='book_update'),
    path('books/<int:pk>/delete/', book_delete_view, name='book_delete'),
    
    path('reviews/', review_list_view, name='review_list'),
    path('reviews/create/', review_create_view, name='review_create'),
    path('reviews/<int:pk>/', review_detail_view, name='review_detail'),
    path('reviews/<int:pk>/update/', review_update_view, name='review_update'),
    path('reviews/<int:pk>/delete/', review_delete_view, name='review_delete'),
]