from django.shortcuts import render, redirect, get_object_or_404
from django.db import models
from django.core.mail import send_mail
import uuid
from django.contrib import messages
from .filter import *
from .models import UserModel, Category, Author, Book, Review
from django.db.models import Avg, Count, Sum


def home_view(request):
    books = Book.objects.select_related('author', 'category')
    return render(request, 'home.html', {'books': books})


def statistics_view(request):
    total_books = Book.objects.count()

    avg_price = Book.objects.aggregate(Avg('price'))['price__avg']
    
    books_with_avg_rating = Book.objects.annotate(
        avg_rating=Avg('review__rating'),
        review_count=Count('review'))

    authors_with_book_count = Author.objects.annotate(
        book_count=Count('book')
    ).order_by('-book_count')
    
    context = {
        'total_books': total_books,
        'avg_price': avg_price,
        'books_with_avg_rating': books_with_avg_rating,
        'authors_with_book_count': authors_with_book_count,
    }
    return render(request, 'statistics.html', context)


def profile_view(request):
    user = get_current_user(request)
    if not user:
        messages.error(request, 'Please login first!')
        return redirect('login')
    
    user_books = Book.objects.filter(created_by=user)
    user_reviews = Review.objects.filter(user=user).select_related('book')
    
    return render(request, 'profile.html', {
        'user': user,
        'user_books': user_books,
        'user_reviews': user_reviews,
    })


def get_current_user(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return None
    return UserModel.objects.filter(id=user_id).first()


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if not username or not email or not password or not confirm_password:
            messages.error(request, 'Fill the fields!')
            return render(request, 'register.html')

        if password != confirm_password:
            messages.error(request, 'Passwords dont match!')
            return render(request, 'register.html')
        
        if UserModel.objects.filter(username=username).exists():
            messages.error(request, 'This username is already exists!')
            return render(request, 'register.html')
        
        if UserModel.objects.filter(email=email).exists():
            messages.error(request, 'This email is already exists!')
            return render(request, 'register.html')
        
        user = UserModel(username=username, email=email)
        user.set_password(password)
        user.save()

        link = f'http://127.0.0.1:8000/verify/{user.email_token}/'

        send_mail(
            'Verify your email',
            f'Click to verify: {link}',
            None,
            [email]
        )

        return render(request, 'check_email.html', {'verify_link': link})
    
    return render(request, 'register.html')


def verify_email_view(request, token):
        user = UserModel.objects.filter(email_token=token).first()

        if user:
            user.is_active = True
            user.save()
            messages.success(request, 'Email successfully verified! Now go and login.')
            return redirect('login')
        
        messages.error(request, 'Invalid token! Register again.')
        return redirect('register')


def login_email_view(request):
    if request.method != 'POST':
        return render(request, 'login.html')

    email = request.POST.get('email')
    password = request.POST.get('password')

    user = UserModel.objects.filter(email=email).first()

    if not user:
        messages.error(request, 'Invalid email or password!')
        return render(request, 'login.html')

    if not user.check_password(password):
        messages.error(request, 'Invalid email or password!')
        return render(request, 'login.html')

    if not user.is_active:
        messages.error(request, 'Please verify your email first!')
        return render(request, 'login.html')

    request.session['user_id'] = user.id
    messages.success(request, 'You have successfully logged in!')
    return redirect('home')


def reset_request_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        user = UserModel.objects.filter(email=email).first()

        link = '#'
        
        if user:
            user.reset_token = uuid.uuid4()
            user.save()
        
            link = f'http://127.0.0.1:8000/reset/{user.reset_token}/'
        
            send_mail(
                'Reset password',
                f'Reset here: {link}',
                None,
                [email]
            )
        
        messages.success(request, 'If this email exists — a letter has been sent!')
        
        return render(request, 'check_email.html', {'verify_link': link})
    
    return render(request, 'reset_request.html')


def reset_confirm_view(request, token):
    user = UserModel.objects.filter(reset_token=token).first()

    if not user:
        messages.error(request, 'Invalid link!')
        return redirect('register')
    
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if new_password != confirm_password:
            messages.error(request, 'Passwords dont match!')
            return render(request, 'reset_confirm.html')
        
        user.set_password(new_password)
        user.reset_token = None
        user.save()
        
        messages.success(request, 'Password successfully changed!')
        return redirect('login')
    
    return render(request, 'reset_confirm.html')


def change_password_view(request):
    user_id = request.session.get('user_id')

    if not user_id:
        return redirect('login')
    
    user = UserModel.objects.get(id=user_id)

    if request.method == 'POST':
        old = request.POST.get('old')
        new = request.POST.get('new')
        confirm = request.POST.get('confirm')

        if not user.check_password(old):
            messages.error(request, 'Old password is incorrect!')
            return render(request, 'change_password.html')
        
        if new != confirm:
            messages.error(request, 'Passwords dont match!')
            return render(request, 'change_password.html')
        
        user.set_password(new)
        user.save()

        messages.success(request, 'Password successfully updated!')
        return redirect('login')
    
    return render(request, 'change_password.html')


def logout_view(request):
    request.session.flush()
    return redirect('logout_page')


def logout_page_view(request):
    return render(request, 'logout.html')


def category_list_view(request):
    category_filter = CategoryFilter(request.GET, queryset=Category.objects.all().order_by('name'))
    return render(request, 'category_list.html', {
        'categories': category_filter.qs,
        'filter': category_filter,
    })


def category_detail_view(request, pk):
    category = get_object_or_404(Category, id=pk)
    return render(request, 'category_detail.html', {'category': category})


def category_create_view(request):
    user = get_current_user(request)
    if not user:
        messages.error(request, "You need to login first!")
        return redirect('login')

    if request.method == 'POST':
        name = request.POST.get('name')
        Category.objects.create(name=name)
        messages.success(request, f'Category "{name}" created successfully!')
        return redirect('category_list')
    
    return render(request, 'category_create.html')


def category_update_view(request, pk):
    user = get_current_user(request)
    if not user:
        messages.error(request, "You need to login first!")
        return redirect('login')

    category = get_object_or_404(Category, id=pk)

    if request.method == 'POST':
        name = request.POST.get('name')

        category.name = name
        category.save()
        messages.success(request, 'Category updated successfully!')  
        return redirect('category_detail', pk=category.id)
    
    return render(request, 'category_update.html', {'category': category})


def category_delete_view(request, pk):
    user = get_current_user(request)
    if not user:
        messages.error(request, "You need to login first!")
        return redirect('login')

    category = get_object_or_404(Category, id=pk)
    
    if request.method == 'POST':
        category.delete()
        messages.success(request, f'Category deleted successfully!')  
        return redirect('category_list')
    
    return render(request, 'category_delete.html', {'category': category})


def author_list_view(request):    
    author_filter = AuthorFilter(request.GET, Author.objects.all().order_by('full_name'))

    return render(request, 'author_list.html', {
        'authors': author_filter.qs,
        'filter': author_filter,
    })


def author_detail(request, pk):
    author = get_object_or_404(Author, id=pk)
    return render(request, 'author_detail.html', {'author': author})


def author_create_view(request):
    user = get_current_user(request)
    if not user:
        messages.error(request, "You need to login first!")
        return redirect('login')

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        bio = request.POST.get('bio')
        Author.objects.create(full_name=full_name, bio=bio)
        messages.success(request, f'Author "{full_name}" created successfully!')  
        return redirect('author_list')
    
    return render(request, 'author_create.html')


def author_update_view(request, pk):
    user = get_current_user(request)
    if not user:
        messages.error(request, "You need to login first!")
        return redirect('login')

    author = get_object_or_404(Author, id=pk)

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        bio = request.POST.get('bio')

        author.full_name = full_name
        author.bio = bio
        author.save()
        messages.success(request, 'Author updated successfully!')  
        return redirect('author_detail', pk=author.id)
    
    return render(request, 'author_update.html', {'author': author})


def author_delete_view(request, pk):
    user = get_current_user(request)
    if not user:
        messages.error(request, "You need to login first!")
        return redirect('login')

    author = get_object_or_404(Author, id=pk)

    if request.method == 'POST':
        author.delete()
        messages.success(request, f'Author deleted successfully!')  
        return redirect('author_list')
    
    return render(request, 'author_delete.html', {'author': author})


def book_list_view(request):    
    queryset = Book.objects.select_related('category', 'author', 'created_by')

    if request.GET.get('exclude_expensive'):
        queryset = queryset.exclude(price__gte=1000)
    book_filter = BookFilter(request.GET, queryset=queryset)

    return render(request, 'book_list.html', {
        'books': book_filter.qs,
        'filter': book_filter,
    })


def book_detail_view(request, pk):
    book = get_object_or_404(Book.objects.select_related('category', 'author', 'created_by').prefetch_related('review_set'), id=pk)
    return render(request, 'book_detail.html', {'book': book})


def book_create_view(request):
    user = get_current_user(request)
    if not user:
        messages.error(request, "You need to login first!")
        return redirect('login')

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        price = request.POST.get('price')
        author_id = request.POST.get('author')
        category_id = request.POST.get('category')
        cover_image = request.FILES.get('cover_image')
        Book.objects.create(title=title, description=description, price=price, author_id=author_id, category_id=category_id, created_by=user, cover_image=cover_image)
        messages.success(request, f'Book "{title}" created successfully!')
        return redirect('book_list')
    
    categories = Category.objects.all()
    authors = Author.objects.all()
    return render(request, 'book_create.html', {'categories': categories, 'authors': authors})


def book_update_view(request, pk):
    user = get_current_user(request)
    if not user:
        messages.error(request, "You need to login first!")
        return redirect('login')

    book = get_object_or_404(Book, id=pk)

    if book.created_by != user:
        messages.error(request, "You can only edit your own books!")
        return redirect('book_list')

    if request.method == 'POST':
        book.title = request.POST.get('title')
        book.description = request.POST.get('description')
        book.price = request.POST.get('price')
        book.author_id = request.POST.get('author')
        book.category_id = request.POST.get('category')
        cover_image = request.FILES.get('cover_image')
        if cover_image:
            book.cover_image = cover_image
        book.save()
        messages.success(request, 'Book updated successfully!')
        return redirect('book_detail', pk=book.id)

    categories = Category.objects.all()
    authors = Author.objects.all()
    return render(request, 'book_update.html', {'book': book, 'categories': categories, 'authors': authors})


def book_delete_view(request, pk):
    user = get_current_user(request)
    if not user:
        messages.error(request, 'You need to login first!')
        return redirect('login')
    
    book = get_object_or_404(Book, id=pk)

    if book.created_by != user:
        messages.error(request, "You can only delete your own books!")
        return redirect('book_list')

    if request.method == 'POST':
        book.delete()
        messages.success(request, f'Book deleted successfully!')
        return redirect('book_list')
    
    return render(request, 'book_delete.html', {'book': book})


def review_list_view(request):
    review_filter = ReviewFilter(request.GET, Review.objects.select_related('book', 'user'))
    return render(request, 'review_list.html', {
        'reviews': review_filter.qs,
        'filter': review_filter,
    })


def review_detail_view(request, pk):
    review = get_object_or_404(Review.objects.select_related('book', 'user'), id=pk)
    return render(request, 'review_detail.html', {'review': review})


def review_create_view(request):
    user = get_current_user(request)
    if not user:
        messages.error(request, 'You need to login first!')
        return redirect('login')
    
    if request.method == 'POST':
        book_id = request.POST.get('book')
        text = request.POST.get('text')
        rating = request.POST.get('rating')
        Review.objects.create(book_id=book_id, user=user, text=text, rating=rating)
        messages.success(request, 'Review added successfully!')
        return redirect('review_list')

    books = Book.objects.all()
    return render(request, 'review_create.html', {'books': books})


def review_update_view(request, pk):
    user = get_current_user(request)
    if not user:
        messages.error(request, 'You need to login first!')
        return redirect('login')
    
    review = get_object_or_404(Review, id=pk)

    if review.user != user:
        messages.error(request, "You can only edit your own reviews!")
        return redirect('review_list')

    if request.method == 'POST':
        review.book_id = request.POST.get('book')
        review.text = request.POST.get('text')
        review.rating = request.POST.get('rating')
        review.save()
        messages.success(request, 'Review updated successfully!')  
        return redirect('review_detail', pk=review.id)
    
    books = Book.objects.all()
    return render(request, 'review_update.html', {'review': review, 'books': books})


def review_delete_view(request, pk):
    user = get_current_user(request)
    if not user:
        messages.error(request, 'You need to login first!')
        return redirect('login')
    
    review = get_object_or_404(Review, id=pk)

    if review.user != user:
        messages.error(request, "You can only delete your own reviews!")
        return redirect('review_list')

    if request.method == 'POST':
        review.delete()
        messages.success(request, 'Review deleted successfully!')
        return redirect('review_list')
    
    return render(request, 'review_delete.html', {'review': review})