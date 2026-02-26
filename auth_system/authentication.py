from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from users.models import User
from auth_system.utils.tokens import decode_access_token


class JWTAuthentication(BaseAuthentication):
    def authenticate_header(self, request):
        return 'Bearer realm="api"'

    def authenticate(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None

        if not auth_header.startswith("Bearer "):
            return None

        token = auth_header.split(" ")[1]

        try:
            payload = decode_access_token(token)
        except Exception:
            raise AuthenticationFailed("Invalid or expired token")

        user_id = payload.get("sub")

        if not user_id:
            raise AuthenticationFailed("Invalid token payload")

        try:
            user = User.objects.filter(id=user_id, is_active=True).first()
        except User.DoesNotExist:
            raise AuthenticationFailed("User not found")

        return (user, token)