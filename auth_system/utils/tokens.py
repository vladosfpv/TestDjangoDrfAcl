from datetime import datetime, timedelta, timezone  as dt_timezone
from datetime import timedelta
from auth_system.models import RefreshToken
from django.utils import timezone
from django.conf import settings
import jwt
import secrets


def create_access_token(user_id: str) -> str:
    now = datetime.now(dt_timezone.utc)
    exp = now + timedelta(seconds=settings.JWT_ACCESS_TTL_SECONDS)

    payload = {
        "sub": str(user_id),
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

def decode_access_token(token: str) -> dict:
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])

def create_refresh_token(user):
    token = secrets.token_urlsafe(48)
    expires_at = timezone.now() + timedelta(days=settings.JWT_REFRESH_TTL_DAYS)
    RefreshToken.objects.create(user=user, token=token, expires_at=expires_at)
    return token