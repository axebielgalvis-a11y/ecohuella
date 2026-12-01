"""Interfaces que la capa de infraestructura debe implementar

Los casos de uso dependen de estas interfaces y no de psycopg, bcrypt ni PyJWT
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Protocol

from app.domain.entities import (
    Activity,
    ActivityFilters,
    ActivityPage,
    Category,
    CategoryTotal,
    Challenge,
    ChallengeStatus,
    EmissionFactor,
    MonthTotal,
    NewActivity,
    NewChallenge,
    NewEmissionFactor,
    Role,
    User,
    UserChallenge,
    UserCredentials,
)


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...

    def verify(self, password: str, password_hash: str) -> bool: ...


class TokenService(Protocol):
    def create(self, user_id: int, role: Role) -> str: ...

    def read_user_id(self, token: str) -> int:
        """Devuelve el id del usuario o lanza InvalidTokenError"""
        ...


class UserRepository(Protocol):
    def get(self, user_id: int) -> User | None: ...

    def get_credentials(self, email: str) -> UserCredentials | None: ...

    def email_exists(self, email: str) -> bool: ...

    def create(self, name: str, email: str, password_hash: str, role: Role) -> User: ...


class CatalogRepository(Protocol):
    def list_categories(self) -> list[Category]: ...

    def category_exists(self, category_id: int) -> bool: ...

    def list_factors(self, category_id: int | None, include_inactive: bool) -> list[EmissionFactor]: ...

    def get_factor(self, factor_id: int) -> EmissionFactor | None: ...

    def create_factor(self, factor: NewEmissionFactor) -> EmissionFactor: ...

    def update_factor(self, factor_id: int, factor: NewEmissionFactor) -> EmissionFactor | None: ...


class ActivityRepository(Protocol):
    def create(self, user_id: int, activity: NewActivity, co2_kg: Decimal) -> Activity: ...

    def get(self, user_id: int, activity_id: int) -> Activity | None:
        """Solo devuelve la actividad si pertenece al usuario (RN-03)"""
        ...

    def list(self, user_id: int, filters: ActivityFilters) -> ActivityPage: ...

    def update(self, user_id: int, activity_id: int, activity: NewActivity, co2_kg: Decimal) -> Activity | None: ...

    def delete(self, user_id: int, activity_id: int) -> bool: ...

    def totals_by_category(self, user_id: int, date_from: date, date_to: date) -> list[CategoryTotal]: ...

    def totals_by_month(self, user_id: int, date_from: date, date_to: date) -> list[MonthTotal]: ...

    def count(self, user_id: int, date_from: date, date_to: date) -> int: ...

    def total_in_category(self, user_id: int, category_id: int, date_from: date, date_to: date) -> Decimal: ...


class ChallengeRepository(Protocol):
    def list(self, include_inactive: bool) -> list[Challenge]: ...

    def get(self, challenge_id: int) -> Challenge | None: ...

    def create(self, challenge: NewChallenge) -> Challenge: ...

    def update(self, challenge_id: int, challenge: NewChallenge) -> Challenge | None: ...

    def list_for_user(self, user_id: int) -> list[UserChallenge]: ...

    def enroll(self, user_id: int, challenge_id: int, start_date: date, end_date: date) -> UserChallenge: ...

    def update_status(self, enrollment_id: int, status: ChallengeStatus) -> None: ...
