from django.urls import path
from webapp import views

urlpatterns = [
    path("register/", views.register_page, name="register_page"),
    path("login/", views.login_page, name="login_page"),
    path("profile/", views.profile_page, name="profile_page"),
]