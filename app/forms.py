from django import forms
from .models import Category, Author, Book, Review


class CategoryForm(forms.ModelForm):
    name = forms.CharField(
        max_length=120,
        label="Category Name",
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'e.g. Science Fiction'
        })
    )

    class Meta:
        model = Category
        fields = ['name']


class AuthorForm(forms.ModelForm):
    full_name = forms.CharField(
        max_length=150,
        label="Full Name",
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'e.g. Leo Tolstoy'
        })
    )
    bio = forms.CharField(
        label="Biography",
        widget=forms.Textarea(attrs={
            'class': 'form-input form-textarea',
            'rows': 6,
            'placeholder': 'Write a short biography...'
        })
    )

    class Meta:
        model = Author
        fields = ['full_name', 'bio']


class BookForm(forms.ModelForm):
    title = forms.CharField(
        max_length=120,
        label="Title",
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'e.g. The Great Gatsby'
        })
    )
    description = forms.CharField(
        label="Description",
        widget=forms.Textarea(attrs={
            'class': 'form-input form-textarea',
            'rows': 5,
            'placeholder': 'Write a short description...'
        })
    )
    price = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        label="Price ($)",
        widget=forms.NumberInput(attrs={
            'class': 'form-input',
            'placeholder': 'e.g. 19.99',
            'step': '0.01',
            'min': '0'
        })
    )
    author = forms.ModelChoiceField(
        queryset=Author.objects.all(),
        label="Author",
        widget=forms.Select(attrs={'class': 'form-input'})
    )
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        label="Category",
        widget=forms.Select(attrs={'class': 'form-input'})
    )
    cover_image = forms.ImageField(
        label="Cover Image",
        required=False,
        widget=forms.ClearableFileInput(attrs={'class': 'form-file'})
    )

    class Meta:
        model = Book
        fields = ['title', 'description', 'price', 'author', 'category', 'cover_image']


class ReviewForm(forms.ModelForm):
    RATING_CHOICES = [
        (1, '⭐ 1 — Poor'),
        (2, '⭐⭐ 2 — Fair'),
        (3, '⭐⭐⭐ 3 — Good'),
        (4, '⭐⭐⭐⭐ 4 — Very Good'),
        (5, '⭐⭐⭐⭐⭐ 5 — Excellent'),
    ]

    book = forms.ModelChoiceField(
        queryset=Book.objects.all(),
        label="Book",
        widget=forms.Select(attrs={'class': 'form-input'})
    )
    rating = forms.ChoiceField(
        choices=RATING_CHOICES,
        label="Rating",
        widget=forms.Select(attrs={'class': 'form-input'})
    )
    text = forms.CharField(
        label="Your Review",
        widget=forms.Textarea(attrs={
            'class': 'form-input form-textarea',
            'rows': 6,
            'placeholder': 'Write your thoughts about this book...'
        })
    )

    class Meta:
        model = Review
        fields = ['book', 'rating', 'text']