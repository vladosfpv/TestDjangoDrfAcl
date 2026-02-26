from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie

@ensure_csrf_cookie
def register_page(request):
    return render(request, "auth/register.html")

@ensure_csrf_cookie
def login_page(request):
    return render(request, "auth/login.html")

@ensure_csrf_cookie
def profile_page(request):
    return render(request, "auth/profile.html")