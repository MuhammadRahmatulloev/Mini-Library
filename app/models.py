from django.db import models
from django.contrib.auth.hashers import make_password, check_password
import uuid


class UserModel(models.Model):
    username = models.CharField(max_length=100, null=True, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=300, null=True)
    is_active = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    email_token = models.UUIDField(default=uuid.uuid4)
    otp_code = models.CharField(max_length=6, null=True, blank=True)
    reset_token = models.UUIDField(null=True, blank=True)

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    def __str__(self):
        return f'{self.username} - {self.email}'


class Category(models.Model):
    name = models.CharField(max_length=120)

    def __str__(self):
        return self.name


class Author(models.Model):
    full_name = models.CharField(max_length=150)
    bio = models.TextField()

    def __str__(self):
        return self.full_name


class Book(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    cover_image = models.ImageField(upload_to='cover_image/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    created_by = models.ForeignKey(UserModel, on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.title} - {self.created_by}'


class Review(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    user = models.ForeignKey(UserModel, on_delete=models.CASCADE)
    text = models.TextField()
    rating = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.book} - {self.user}'