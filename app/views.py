from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView, View)
from django.urls import reverse_lazy
from django.contrib import messages
from django.core.mail import send_mail
from django.db.models import Avg, Count
import uuid
import random
from .models import UserModel, Category, Author, Book, Review
from .filter import CategoryFilter, AuthorFilter, BookFilter, ReviewFilter
from .forms import CategoryForm, AuthorForm, BookForm, ReviewForm
from .permissions import SessionLoginRequiredMixin, OwnerOrAdminRequiredMixin


def get_current_user(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return None
    return UserModel.objects.filter(id=user_id).first()


def generate_otp():
    return str(random.randint(100000, 999999))


def send_otp_email(email, otp, subject='Mini Library — Verification Code', username=''):
    send_mail(
        subject=subject,
        message=(
            f'Hello{" " + username if username else ""}!\n\n'
            f'Your verification code is:\n\n'
            f'        {otp}\n\n'
            f'Enter this 6-digit code on the verification page.\n'
            f'The code is valid for one use only.\n\n'
            f'— Mini Library Team'
        ),
        from_email=None,
        recipient_list=[email],
        fail_silently=False,
    )


class HomeView(ListView):
    model = Book
    template_name = 'home.html'
    context_object_name = 'books'

    def get_queryset(self):
        return Book.objects.select_related('author', 'category')


class StatisticsView(TemplateView):
    template_name = 'statistics.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_books'] = Book.objects.count()
        context['avg_price'] = Book.objects.aggregate(Avg('price'))['price__avg']
        context['books_with_avg_rating'] = Book.objects.annotate(
            avg_rating=Avg('review__rating'),
            review_count=Count('review')
        )
        context['authors_with_book_count'] = Author.objects.annotate(
            book_count=Count('book')
        ).order_by('-book_count')
        return context


class ProfileView(View):
    def get(self, request):
        user = get_current_user(request)
        if not user:
            messages.error(request, 'Please login first!')
            return redirect('login')
        return render(request, 'profile.html', {
            'user': user,
            'user_books': Book.objects.filter(created_by=user),
            'user_reviews': Review.objects.filter(user=user).select_related('book'),
        })


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email    = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm  = request.POST.get('confirm_password', '')

        if not all([username, email, password, confirm]):
            messages.error(request, 'Please fill in all fields!')
            return render(request, 'register.html')

        if password != confirm:
            messages.error(request, 'Passwords do not match!')
            return render(request, 'register.html')

        if UserModel.objects.filter(username=username).exists():
            messages.error(request, 'This username is already taken!')
            return render(request, 'register.html')

        if UserModel.objects.filter(email=email).exists():
            messages.error(request, 'This email is already registered!')
            return render(request, 'register.html')

        user = UserModel(username=username, email=email)
        user.set_password(password)
        otp = generate_otp()
        user.otp_code = otp
        user.save()

        request.session['pending_user_id'] = user.id

        try:
            send_otp_email(
                email=email,
                otp=otp,
                subject='Mini Library — Email Verification Code',
                username=username,
            )
        except Exception:
            messages.warning(request, f'Email could not be sent. Your OTP code: {otp}')

        return redirect('verify_otp')
    return render(request, 'register.html')


def verify_otp_view(request):
    pending_id = request.session.get('pending_user_id')
    if not pending_id:
        messages.error(request, 'No pending verification. Please register first.')
        return redirect('register')

    user = UserModel.objects.filter(id=pending_id).first()
    if not user:
        messages.error(request, 'User not found. Please register again.')
        return redirect('register')

    if request.method == 'POST':
        entered = request.POST.get('otp_code', '').strip()
        if entered == user.otp_code:
            user.is_active = True
            user.otp_code = None
            user.save()
            del request.session['pending_user_id']
            messages.success(request, 'Email verified! You can now log in.')
            return redirect('login')
        else:
            messages.error(request, 'Invalid code. Please try again.')

    return render(request, 'verify_otp.html', {'email': user.email})


def login_email_view(request):
    if request.method != 'POST':
        return render(request, 'login.html')

    email    = request.POST.get('email', '').strip()
    password = request.POST.get('password', '')
    user     = UserModel.objects.filter(email=email).first()

    if not user or not user.check_password(password):
        messages.error(request, 'Invalid email or password!')
        return render(request, 'login.html')

    if not user.is_active:
        messages.error(request, 'Please verify your email first!')
        return render(request, 'login.html')

    request.session['user_id'] = user.id
    messages.success(request, f'Welcome back, {user.username}!')
    return redirect('home')


def logout_view(request):
    request.session.flush()
    return redirect('logout_page')


def logout_page_view(request):
    return render(request, 'logout.html')


def reset_request_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        user  = UserModel.objects.filter(email=email).first()

        if user:
            otp = generate_otp()
            user.otp_code = otp
            user.save()
            request.session['reset_email'] = email

            try:
                send_otp_email(
                    email=email,
                    otp=otp,
                    subject='Mini Library — Password Reset Code',
                    username=user.username,
                )
            except Exception:
                messages.warning(request, f'Email not sent. Your reset code: {otp}')

        messages.success(request, 'If this email exists — a reset code has been sent!')
        return redirect('reset_verify_otp')

    return render(request, 'reset_request.html')


def reset_verify_otp_view(request):
    email = request.session.get('reset_email')
    if not email:
        messages.error(request, 'Session expired. Please request a reset again.')
        return redirect('reset_request')

    user = UserModel.objects.filter(email=email).first()
    if not user:
        messages.error(request, 'User not found.')
        return redirect('reset_request')

    if request.method == 'POST':
        entered = request.POST.get('otp_code', '').strip()
        if entered == user.otp_code:
            user.otp_code = None
            user.save()
            request.session['reset_verified_id'] = user.id
            del request.session['reset_email']
            return redirect('reset_new_password')
        else:
            messages.error(request, 'Invalid code. Please try again.')

    return render(request, 'reset_verify_otp.html', {'email': email})


def reset_new_password_view(request):
    verified_id = request.session.get('reset_verified_id')
    if not verified_id:
        messages.error(request, 'Session expired. Please request a reset again.')
        return redirect('reset_request')

    user = UserModel.objects.filter(id=verified_id).first()
    if not user:
        return redirect('reset_request')

    if request.method == 'POST':
        new_password = request.POST.get('new_password', '')
        confirm      = request.POST.get('confirm_password', '')

        if new_password != confirm:
            messages.error(request, 'Passwords do not match!')
            return render(request, 'reset_confirm.html')

        user.set_password(new_password)
        user.save()
        del request.session['reset_verified_id']
        messages.success(request, 'Password changed successfully! Please log in.')
        return redirect('login')

    return render(request, 'reset_confirm.html')


def change_password_view(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    user = get_object_or_404(UserModel, id=user_id)

    if request.method == 'POST':
        old     = request.POST.get('old', '')
        new     = request.POST.get('new', '')
        confirm = request.POST.get('confirm', '')

        if not user.check_password(old):
            messages.error(request, 'Old password is incorrect!')
            return render(request, 'change_password.html')

        if new != confirm:
            messages.error(request, 'New passwords do not match!')
            return render(request, 'change_password.html')

        user.set_password(new)
        user.save()
        messages.success(request, 'Password updated successfully!')
        return redirect('login')

    return render(request, 'change_password.html')


class CategoryListView(ListView):
    model = Category
    template_name = 'category_list.html'
    context_object_name = 'categories'

    def get_queryset(self):
        self.filterset = CategoryFilter(
            self.request.GET,
            queryset=Category.objects.all().order_by('name')
        )
        return self.filterset.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter'] = self.filterset
        return context


class CategoryDetailView(DetailView):
    model = Category
    template_name = 'category_detail.html'
    context_object_name = 'category'


class CategoryCreateView(SessionLoginRequiredMixin, CreateView):
    model = Category
    template_name = 'category_create.html'
    form_class = CategoryForm
    success_url = reverse_lazy('category_list')

    def form_valid(self, form):
        messages.success(self.request, 'Category created successfully!')
        return super().form_valid(form)


class CategoryUpdateView(SessionLoginRequiredMixin, UpdateView):
    model = Category
    template_name = 'category_update.html'
    form_class = CategoryForm
    context_object_name = 'category'

    def get_success_url(self):
        return reverse_lazy('category_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Category updated successfully!')
        return super().form_valid(form)


class CategoryDeleteView(SessionLoginRequiredMixin, DeleteView):
    model = Category
    template_name = 'category_delete.html'
    context_object_name = 'category'
    success_url = reverse_lazy('category_list')

    def form_valid(self, form):
        messages.success(self.request, 'Category deleted successfully!')
        return super().form_valid(form)


class AuthorListView(ListView):
    model = Author
    template_name = 'author_list.html'
    context_object_name = 'authors'

    def get_queryset(self):
        self.filterset = AuthorFilter(self.request.GET, queryset=Author.objects.all().order_by('full_name'))
        return self.filterset.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter'] = self.filterset
        return context


class AuthorDetailView(DetailView):
    model = Author
    template_name = 'author_detail.html'
    context_object_name = 'author'


class AuthorCreateView(SessionLoginRequiredMixin, CreateView):
    model = Author
    template_name = 'author_create.html'
    form_class = AuthorForm
    success_url = reverse_lazy('author_list')

    def form_valid(self, form):
        messages.success(self.request, f'Author "{form.instance.full_name}" created!')
        return super().form_valid(form)


class AuthorUpdateView(SessionLoginRequiredMixin, UpdateView):
    model = Author
    template_name = 'author_update.html'
    form_class = AuthorForm
    context_object_name = 'author'

    def get_success_url(self):
        return reverse_lazy('author_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Author updated successfully!')
        return super().form_valid(form)


class AuthorDeleteView(SessionLoginRequiredMixin, DeleteView):
    model = Author
    template_name = 'author_delete.html'
    context_object_name = 'author'
    success_url = reverse_lazy('author_list')

    def form_valid(self, form):
        messages.success(self.request, 'Author deleted successfully!')
        return super().form_valid(form)


class BookListView(ListView):
    model = Book
    template_name = 'book_list.html'
    context_object_name = 'books'

    def get_queryset(self):
        queryset = Book.objects.select_related('category', 'author', 'created_by')
        if self.request.GET.get('exclude_expensive'):
            queryset = queryset.exclude(price__gte=1000)
        self.filterset = BookFilter(self.request.GET, queryset=queryset)
        return self.filterset.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter'] = self.filterset
        return context


class BookDetailView(DetailView):
    model = Book
    template_name = 'book_detail.html'
    context_object_name = 'book'

    def get_queryset(self):
        return Book.objects.select_related(
            'category', 'author', 'created_by'
        ).prefetch_related('review_set')


class BookCreateView(SessionLoginRequiredMixin, CreateView):
    model = Book
    template_name = 'book_create.html'
    form_class = BookForm
    success_url = reverse_lazy('book_list')

    def form_valid(self, form):
        form.instance.created_by = get_current_user(self.request)
        messages.success(self.request, f'Book "{form.instance.title}" created!')
        return super().form_valid(form)


class BookUpdateView(OwnerOrAdminRequiredMixin, UpdateView):
    model = Book
    template_name = 'book_update.html'
    form_class = BookForm
    context_object_name = 'book'
    owner_field = 'created_by'
    fail_redirect = 'book_list'

    def get_success_url(self):
        return reverse_lazy('book_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Book updated successfully!')
        return super().form_valid(form)


class BookDeleteView(OwnerOrAdminRequiredMixin, DeleteView):
    model = Book
    template_name = 'book_delete.html'
    context_object_name = 'book'
    owner_field = 'created_by'
    fail_redirect = 'book_list'
    success_url = reverse_lazy('book_list')

    def form_valid(self, form):
        messages.success(self.request, 'Book deleted successfully!')
        return super().form_valid(form)


class ReviewListView(ListView):
    model = Review
    template_name = 'review_list.html'
    context_object_name = 'reviews'

    def get_queryset(self):
        self.filterset = ReviewFilter(
            self.request.GET,
            queryset=Review.objects.select_related('book', 'user')
        )
        return self.filterset.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter'] = self.filterset
        return context


class ReviewDetailView(DetailView):
    model = Review
    template_name = 'review_detail.html'
    context_object_name = 'review'

    def get_queryset(self):
        return Review.objects.select_related('book', 'user')


class ReviewCreateView(SessionLoginRequiredMixin, CreateView):
    model = Review
    template_name = 'review_create.html'
    form_class = ReviewForm
    success_url = reverse_lazy('review_list')

    def form_valid(self, form):
        form.instance.user = get_current_user(self.request)
        messages.success(self.request, 'Review added successfully!')
        return super().form_valid(form)


class ReviewUpdateView(OwnerOrAdminRequiredMixin, UpdateView):
    model = Review
    template_name = 'review_update.html'
    form_class = ReviewForm
    context_object_name = 'review'
    owner_field = 'user'
    fail_redirect = 'review_list'

    def get_success_url(self):
        return reverse_lazy('review_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Review updated successfully!')
        return super().form_valid(form)


class ReviewDeleteView(OwnerOrAdminRequiredMixin, DeleteView):
    model = Review
    template_name = 'review_delete.html'
    context_object_name = 'review'
    owner_field = 'user'
    fail_redirect = 'review_list'
    success_url = reverse_lazy('review_list')

    def form_valid(self, form):
        messages.success(self.request, 'Review deleted successfully!')
        return super().form_valid(form)