"""Conecta los casos de uso con sus implementaciones concretas"""

from collections.abc import Iterator

import psycopg
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.application.errors import InvalidTokenError
from app.application.use_cases import (
    CreateActivity,
    DeleteActivity,
    GetCurrentUser,
    GetSummary,
    JoinChallenge,
    ListActivities,
    ListCategories,
    ListChallenges,
    ListFactors,
    ListMyChallenges,
    LoginUser,
    RegisterUser,
    SaveChallenge,
    SaveFactor,
    UpdateActivity,
    ensure_admin,
)
from app.domain.entities import User
from app.infrastructure.config import get_settings
from app.infrastructure.database import connect
from app.infrastructure.repositories import (
    PostgresActivityRepository,
    PostgresCatalogRepository,
    PostgresChallengeRepository,
    PostgresUserRepository,
)
from app.infrastructure.security import BcryptPasswordHasher, JwtTokenService

bearer = HTTPBearer(auto_error=False)


def get_connection() -> Iterator[psycopg.Connection]:
    with connect() as conn:
        yield conn


def get_token_service() -> JwtTokenService:
    settings = get_settings()
    return JwtTokenService(settings.jwt_secret, settings.jwt_expire_minutes)


def get_register_user(conn=Depends(get_connection)) -> RegisterUser:
    return RegisterUser(PostgresUserRepository(conn), BcryptPasswordHasher())


def get_login_user(conn=Depends(get_connection), tokens=Depends(get_token_service)) -> LoginUser:
    return LoginUser(PostgresUserRepository(conn), BcryptPasswordHasher(), tokens)


def get_current_user_use_case(conn=Depends(get_connection), tokens=Depends(get_token_service)) -> GetCurrentUser:
    return GetCurrentUser(PostgresUserRepository(conn), tokens)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    use_case: GetCurrentUser = Depends(get_current_user_use_case),
) -> User:
    """Toda ruta protegida exige el encabezado Authorization: Bearer <token>"""
    if credentials is None:
        raise InvalidTokenError()
    return use_case.execute(credentials.credentials)


def get_admin_user(user: User = Depends(get_current_user)) -> User:
    ensure_admin(user)
    return user


def get_list_categories(conn=Depends(get_connection)) -> ListCategories:
    return ListCategories(PostgresCatalogRepository(conn))


def get_list_factors(conn=Depends(get_connection)) -> ListFactors:
    return ListFactors(PostgresCatalogRepository(conn))


def get_save_factor(conn=Depends(get_connection)) -> SaveFactor:
    return SaveFactor(PostgresCatalogRepository(conn))


def get_create_activity(conn=Depends(get_connection)) -> CreateActivity:
    return CreateActivity(PostgresActivityRepository(conn), PostgresCatalogRepository(conn))


def get_list_activities(conn=Depends(get_connection)) -> ListActivities:
    return ListActivities(PostgresActivityRepository(conn))


def get_update_activity(conn=Depends(get_connection)) -> UpdateActivity:
    return UpdateActivity(PostgresActivityRepository(conn), PostgresCatalogRepository(conn))


def get_delete_activity(conn=Depends(get_connection)) -> DeleteActivity:
    return DeleteActivity(PostgresActivityRepository(conn))


def get_summary(conn=Depends(get_connection)) -> GetSummary:
    return GetSummary(PostgresActivityRepository(conn))


def get_list_challenges(conn=Depends(get_connection)) -> ListChallenges:
    return ListChallenges(PostgresChallengeRepository(conn))


def get_save_challenge(conn=Depends(get_connection)) -> SaveChallenge:
    return SaveChallenge(PostgresChallengeRepository(conn), PostgresCatalogRepository(conn))


def get_list_my_challenges(conn=Depends(get_connection)) -> ListMyChallenges:
    return ListMyChallenges(PostgresChallengeRepository(conn), PostgresActivityRepository(conn))


def get_join_challenge(conn=Depends(get_connection)) -> JoinChallenge:
    return JoinChallenge(PostgresChallengeRepository(conn), PostgresActivityRepository(conn))
