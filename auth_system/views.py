from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth.hashers import check_password, make_password
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import AllowAny
from django.utils import timezone
from .models import RefreshToken

from auth_system.utils.tokens import create_access_token, create_refresh_token

from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status

from users.models import User

from rest_framework.permissions import BasePermission
from users.serializers import UserShortSerializer


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = (request.data.get("email") or "").strip().lower()
        password = request.data.get("password") or ""
        password_repeat = request.data.get("password_repeat") or ""

        first_name = (request.data.get("first_name") or "").strip()
        last_name = (request.data.get("last_name") or "").strip()
        middle_name = (request.data.get("middle_name") or "").strip()

        if not first_name or not last_name:
            return Response({"detail": "Имя и фамилия обязательны"}, status=status.HTTP_400_BAD_REQUEST)
        if not email:
            return Response({"detail": "Email обязателен"}, status=status.HTTP_400_BAD_REQUEST)
        if not password:
            return Response({"detail": "Пароль обязателен"}, status=status.HTTP_400_BAD_REQUEST)
        if password != password_repeat:
            return Response({"password_repeat": ["Пароли не совпадают"]}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(email=email).exists():
            return Response({"email": ["Email уже зарегистрирован"]}, status=status.HTTP_400_BAD_REQUEST)

        role = User.ROLE_ADMIN if email == "admin@test.com" else User.ROLE_USER

        user = User.objects.create(
            email=email,
            first_name=first_name,
            last_name=last_name,
            middle_name=middle_name,
            password_hash=make_password(password),
            is_active=True,
            role=role,
        )

        access = create_access_token(str(user.id))
        refresh = create_refresh_token(user)

        response = Response(
            {
                "id": str(user.id),
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "middle_name": user.middle_name,
                "access": access,
                "role": user.role,
            },
            status=status.HTTP_201_CREATED,
        )
        response.set_cookie(
            key="refresh_token",
            value=refresh,
            httponly=True,
            secure=False,
            samesite="Lax",
            max_age=60 * 60 * 24 * 7,
            path="/api",
        )

        return response


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = (request.data.get("email") or "").strip().lower()
        password = request.data.get("password") or ""

        user = User.objects.filter(email=email, is_active=True).first()
        if not user or not check_password(password, user.password_hash):
            return Response({"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

        access = create_access_token(str(user.id))
        refresh = create_refresh_token(user)

        response = Response(
            {"access": access},
            status=status.HTTP_200_OK
        )

        response.set_cookie(
            key="refresh_token",
            value=refresh,
            httponly=True,
            secure=False,
            samesite="Lax",
            max_age=60 * 60 * 24 * 7,
            path="/api",
        )

        return response


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "id": str(request.user.id),
            "email": request.user.email,
            "first_name": request.user.first_name,
            "last_name": request.user.last_name,
            "middle_name": request.user.middle_name,
            "role": request.user.role,
        })

    def patch(self, request):
        u = request.user
        update_fields = []

        # email
        if "email" in request.data:
            email = (request.data.get("email") or "").strip().lower()
            if not email:
                return Response({"email": ["Email не может быть пустым"]}, status=status.HTTP_400_BAD_REQUEST)

            if email != u.email and User.objects.filter(email=email).exclude(id=u.id).exists():
                return Response(
                    {"email": ["Email уже используется"]},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if email != u.email:
                u.email = email
                update_fields.append("email")

        # last_name
        if "last_name" in request.data:
            last_name = (request.data.get("last_name") or "").strip()
            if not last_name:
                return Response({"last_name": ["Фамилия не может быть пустой"]}, status=status.HTTP_400_BAD_REQUEST)
            if last_name != (u.last_name or ""):
                u.last_name = last_name
                update_fields.append("last_name")

        # first_name
        if "first_name" in request.data:
            first_name = (request.data.get("first_name") or "").strip()
            if not first_name:
                return Response({"first_name": ["Имя не может быть пустым"]}, status=status.HTTP_400_BAD_REQUEST)
            if first_name != (u.first_name or ""):
                u.first_name = first_name
                update_fields.append("first_name")

        # middle_name
        if "middle_name" in request.data:
            middle_name = (request.data.get("middle_name") or "").strip()
            if not middle_name:
                return Response({"middle_name": ["Отчество не может быть пустым"]}, status=status.HTTP_400_BAD_REQUEST)
            if middle_name != (u.middle_name or ""):
                u.middle_name = middle_name
                update_fields.append("middle_name")

        if update_fields:
            u.save(update_fields=update_fields)

        # тут можно отправлять только измененные поля, переписать
        return Response({
            "id": str(u.id),
            "email": u.email,
            "first_name": u.first_name,
            "last_name": u.last_name,
            "middle_name": u.middle_name,
            "role": u.role,
        })

    def delete(self, request):
        user = request.user
        user.is_active = False
        user.save(update_fields=["is_active"])

        return Response({"detail": "Аккаунт деактивирован"}, status=200)


class RefreshView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        token = request.COOKIES.get("refresh_token")

        if not token:
            raise AuthenticationFailed("No refresh token")

        rt = (RefreshToken.objects
              .select_related("user")
              .filter(token=token, revoked_at__isnull=True, expires_at__gt=timezone.now())
              .first())

        if not rt or not rt.user.is_active:
            return Response({"detail": "Invalid refresh token"}, status=status.HTTP_401_UNAUTHORIZED)

        rt.revoked_at = timezone.now()
        rt.save(update_fields=["revoked_at"])

        new_access = create_access_token(rt.user.id)
        new_refresh = create_refresh_token(rt.user)

        response = Response({"access": new_access})

        response.set_cookie(
            key="refresh_token",
            value=new_refresh,
            httponly=True,
            secure=False,
            samesite="Lax",
            max_age=60 * 60 * 24 * 7,
            path="/api",
        )

        return response


class LogoutView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        refresh = request.COOKIES.get("refresh_token")
        if refresh:
            RefreshToken.objects.filter(
                token=refresh,
                revoked_at__isnull=True,
                expires_at__gt=timezone.now()
            ).update(revoked_at=timezone.now())

        resp = Response({"detail": "ok"})
        resp.delete_cookie(key="refresh_token", path="/api")
        resp.delete_cookie("refresh_token", path="/api/refresh")
        return resp


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == User.ROLE_ADMIN)


class UserLookupView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        email = (request.query_params.get("email") or "").strip().lower()
        if not email:
            return Response({"detail": "email is required"}, status=400)

        u = User.objects.filter(email=email, is_active=True).first()
        if not u:
            return Response({"detail": "User not found"}, status=404)

        return Response(UserShortSerializer(u).data)