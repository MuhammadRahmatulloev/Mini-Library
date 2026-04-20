import django_filters
from .models import UserModel, Category, Author, Book, Review


class CategoryFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name='name', lookup_expr='icontains', label='Name')
    
    class Meta:
        model = Category
        fields = []


class AuthorFilter(django_filters.FilterSet):
    full_name = django_filters.CharFilter(field_name='full_name', lookup_expr='icontains', label='Fullname')
    bio = django_filters.CharFilter(field_name='bio', lookup_expr='icontains', label='Bio')

    class Meta:
        model = Author
        fields = []

    
class BookFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(field_name='title', lookup_expr='icontains', label='Title')
    description = django_filters.CharFilter(field_name='description', lookup_expr='icontains', label='Description')

    price = django_filters.NumberFilter(field_name='price', label='Price')
    price__gte = django_filters.NumberFilter(field_name='price', lookup_expr='gte', label='Price from')
    price__lte = django_filters.NumberFilter(field_name='price', lookup_expr='lte', label='Price to')

    created_at = django_filters.DateTimeFilter(field_name='created_at', label='Exact date and time')
    created_at__gte = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte', label='Created after')
    created_at__lte = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte', label='Created before')

    category = django_filters.ModelChoiceFilter(queryset=Category.objects.all())
    author = django_filters.ModelChoiceFilter(queryset=Author.objects.all())
    created_by = django_filters.ModelChoiceFilter(queryset=UserModel.objects.all())

    class Meta:
        model = Book
        fields = []


class ReviewFilter(django_filters.FilterSet):
    book = django_filters.ModelChoiceFilter(queryset=Book.objects.all())
    user = django_filters.ModelChoiceFilter(queryset=UserModel.objects.all())

    text = django_filters.CharFilter(field_name='text', lookup_expr='icontains', label='Text')

    rating = django_filters.NumberFilter(field_name='rating', label='Rating')
    rating__gte = django_filters.NumberFilter(field_name='rating', lookup_expr='gte', label='Rating from')
    rating__lte = django_filters.NumberFilter(field_name='rating', lookup_expr='lte', label='Rating to')

    created_at = django_filters.DateTimeFilter(field_name='created_at', label='Exact date and time')
    created_at__gte = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte', label='Created after')
    created_at__lte = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte', label='Created before')

    class Meta:
        model = Review
        fields = []