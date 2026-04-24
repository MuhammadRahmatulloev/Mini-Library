from django.contrib import admin
from django.contrib.auth.models import User, Group
from .models import UserModel, Category, Author, Book, Review


admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(UserModel)
class UserModelAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'email', 'is_active', 'is_admin')
    search_fields = ('username', 'email')
    list_filter = ('is_active', 'is_admin')
    list_editable = ('is_admin',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name')
    search_fields = ('full_name',)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'price', 'author', 'category', 'created_at', 'created_by')
    list_filter = ('category', 'author')
    search_fields = ('title',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'book', 'user', 'rating', 'created_at')
    list_filter = ('rating',)