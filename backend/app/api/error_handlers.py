"""Convierte los errores en respuestas claras, sin mostrar detalles internos"""

import logging

import psycopg
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.schemas import FIELD_MESSAGES
from app.application.errors import (
    ActivityNotFoundError,
    CategoryNotFoundError,
    ChallengeAlreadyJoinedError,
    ChallengeNotFoundError,
    EmailAlreadyRegisteredError,
    FactorInactiveError,
    FactorNotFoundError,
    ForbiddenError,
    FutureDateError,
    InvalidCredentialsError,
    InvalidTokenError,
)
from app.infrastructure.database import DatabaseNotConfiguredError
from app.infrastructure.security import JwtSecretMissingError

logger = logging.getLogger("ecohuella")

DB_UNAVAILABLE = "Servicio temporalmente no disponible, intenta de nuevo"

# Errores de negocio: código HTTP, mensaje general y, si aplica, el campo afectado
BUSINESS_ERRORS: dict[type[Exception], tuple[int, str, str | None]] = {
    EmailAlreadyRegisteredError: (400, "El correo ya está registrado", "email"),
    InvalidCredentialsError: (401, "Correo o contraseña incorrectos", None),
    InvalidTokenError: (401, "Tu sesión no es válida o expiró, inicia sesión de nuevo", None),
    ForbiddenError: (403, "No tienes permisos para esta acción", None),
    ActivityNotFoundError: (404, "Recurso no encontrado", None),
    ChallengeNotFoundError: (404, "Recurso no encontrado", None),
    FactorNotFoundError: (404, "El tipo de actividad no existe", "factor_id"),
    CategoryNotFoundError: (404, "La categoría no existe", "category_id"),
    FactorInactiveError: (400, "El factor seleccionado no está disponible", "factor_id"),
    ChallengeAlreadyJoinedError: (400, "Ya tienes este reto en curso", None),
    FutureDateError: (422, "Hay datos inválidos, revisa los campos marcados", "date"),
}


def _error(status_code: int, message: str, errors: dict[str, str] | None = None) -> JSONResponse:
    body: dict = {"message": message}
    if errors:
        body["errors"] = errors
    return JSONResponse(status_code=status_code, content=body)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError):
        errors: dict[str, str] = {}
        for err in exc.errors():
            loc = [str(part) for part in err.get("loc", []) if part not in ("body", "query", "path")]
            field = loc[0] if loc else "general"
            errors.setdefault(field, FIELD_MESSAGES.get(field, "Dato inválido"))
        return _error(422, "Hay datos inválidos, revisa los campos marcados", errors)

    def business_handler(_: Request, exc: Exception):
        status_code, message, field = BUSINESS_ERRORS[type(exc)]
        errors = {field: FIELD_MESSAGES.get(field, message) if status_code == 422 else message} if field else None
        return _error(status_code, message, errors)

    for error_type in BUSINESS_ERRORS:
        app.add_exception_handler(error_type, business_handler)

    @app.exception_handler(DatabaseNotConfiguredError)
    async def database_not_configured(_: Request, __: DatabaseNotConfiguredError):
        logger.error("Falta la variable de entorno DATABASE_URL")
        return _error(503, DB_UNAVAILABLE)

    @app.exception_handler(JwtSecretMissingError)
    async def jwt_secret_missing(_: Request, __: JwtSecretMissingError):
        logger.error("Falta la variable de entorno JWT_SECRET")
        return _error(503, DB_UNAVAILABLE)

    @app.exception_handler(psycopg.OperationalError)
    async def database_unavailable(_: Request, exc: psycopg.OperationalError):
        logger.error("Error de conexión con la base de datos: %s", exc)
        return _error(503, DB_UNAVAILABLE)

    @app.exception_handler(psycopg.errors.UniqueViolation)
    async def duplicated(_: Request, exc: psycopg.errors.UniqueViolation):
        logger.warning("Registro duplicado: %s", exc)
        return _error(400, "Ya existe un registro con esos datos")

    @app.exception_handler(Exception)
    async def unexpected_error(_: Request, exc: Exception):
        logger.exception("Error inesperado", exc_info=exc)
        return _error(500, "No pudimos procesar la solicitud, intenta de nuevo")
