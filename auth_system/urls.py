from django.urls import path
from auth_system.views import RegisterView, LoginView, MeView, RefreshView, LogoutView, UserLookupView

urlpatterns = [
    path("register", RegisterView.as_view()),
    path("login", LoginView.as_view()),
    path("me", MeView.as_view()),
    path("refresh", RefreshView.as_view()),
    path("logout", LogoutView.as_view()),
    path("users/lookup", UserLookupView.as_view()),  # ← вот тут
]