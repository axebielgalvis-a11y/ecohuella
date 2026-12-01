"""Cifrado de contraseñas con bcrypt y tokens JWT con PyJWT"""

from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.application.errors import InvalidTokenError
from app.domain.entities import Role

ALGORITHM = "HS256"


class JwtSecretMissingError(Exception):
    """Falta la variable JWT_SECRET"""


class BcryptPasswordHasher:
    def hash(self, password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def verify(self, password: str, password_hash: str) -> bool:
        try:
            return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
        except ValueError:
            return False


class JwtTokenService:
    def __init__(self, secret: str, expire_minutes: int):
        if not secret:
            raise JwtSecretMissingError()
        self._secret = secret
        self._expire = timedelta(minutes=expire_minutes)

    def create(self, user_id: int, role: Role) -> str:
        now = datetime.now(timezone.utc)
        payload = {"sub": str(user_id), "role": role.value, "iat": now, "exp": now + self._expire}
        return jwt.encode(payload, self._secret, algorithm=ALGORITHM)

    def read_user_id(self, token: str) -> int:
        try:
            payload = jwt.decode(token, self._secret, algorithms=[ALGORITHM])
            return int(payload["sub"])
        except (jwt.PyJWTError, KeyError, ValueError) as exc:
            raise InvalidTokenError() from exc
