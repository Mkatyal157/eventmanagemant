# users/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from django.utils.http import url_has_allowed_host_and_scheme  # ✅ needed for safe redirects

from .forms import RegisterForm


def contact(request):
    return render(request, 'users/contact.html')


def about(request):
    return render(request, 'users/about.html')


def home(request):
    return render(request, 'home.html')


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()  # password hashed by UserCreationForm
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    # read next from GET or POST; normalize "None" -> ""
    next_url = (request.GET.get('next') or request.POST.get('next') or '').strip()
    if next_url == 'None':
        next_url = ''

    if request.method == 'POST':
        identifier = request.POST.get('username', '').strip()  # username or email
        password = request.POST.get('password', '')

        # find by username OR email (case-insensitive)
        try:
            user_obj = User.objects.get(Q(username__iexact=identifier) | Q(email__iexact=identifier))
        except User.DoesNotExist:
            user_obj = None

        user = authenticate(request, username=user_obj.username, password=password) if user_obj else None

        if user is not None:
            login(request, user)

            # redirect to a safe local path if provided
            if next_url and next_url.startswith('/') and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}
            ):
                return redirect(next_url)

            return redirect('profile')  # fallback after login

        # invalid credentials → re-render with error and preserve next
        return render(request, 'users/login.html', {'error': 'Invalid credentials', 'next': next_url})

    # GET
    return render(request, 'users/login.html', {'next': next_url})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def profile(request):
    return render(request, 'users/profile.html')
