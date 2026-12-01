"""Esquemas de Pydantic, validan lo que entra y dan forma a lo que sale de la API"""

from datetime import date as Date
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.domain.entities import (
    MAX_QUANTITY,
    MIN_QUANTITY,
    Activity,
    ActivityPage,
    Category,
    Challenge,
    ChallengeStatus,
    EmissionFactor,
    Role,
    Summary,
    User,
    UserChallenge,
    today_colombia,
)

# Mensajes en español que se devuelven por campo cuando la validación falla
FIELD_MESSAGES = {
    "name": "El nombre debe tener entre 2 y 100 caracteres",
    "email": "Escribe un correo electrónico válido",
    "password": "La contraseña debe tener entre 8 y 72 caracteres",
    "factor_id": "Selecciona un tipo de actividad válido",
    "quantity": "La cantidad debe ser mayor que 0 y menor que 100.000",
    "date": "La fecha no es válida o está en el futuro",
    "note": "La nota no puede superar 255 caracteres",
    "category_id": "Selecciona una categoría válida",
    "unit": "La unidad debe tener entre 1 y 20 caracteres",
    "kg_co2_per_unit": "El factor debe estar entre 0 y 10.000 kg de CO₂",
    "source": "La fuente debe tener entre 2 y 200 caracteres",
    "title": "El título debe tener entre 3 y 100 caracteres",
    "description": "La descripción debe tener entre 5 y 255 caracteres",
    "max_co2_kg": "La meta debe estar entre 0 y 10.000 kg de CO₂",
    "duration_days": "La duración debe estar entre 1 y 90 días",
    "active": "Indica si está activo",
    "page": "La página debe ser 1 o mayor",
    "page_size": "El tamaño de página debe estar entre 1 y 100",
    "date_from": "La fecha inicial no es válida",
    "date_to": "La fecha final no es válida",
}

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


def _strip(value):
    return value.strip() if isinstance(value, str) else value


# --- Autenticación -----------------------------------------------------------


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(max_length=150, pattern=EMAIL_PATTERN)
    # bcrypt solo usa los primeros 72 bytes, por eso se limita
    password: str = Field(min_length=8, max_length=72)

    @field_validator("name", "email", mode="before")
    @classmethod
    def strip_text(cls, value):
        return _strip(value)


class LoginIn(BaseModel):
    email: str = Field(min_length=3, max_length=150)
    password: str = Field(min_length=1, max_length=72)


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: Role
    created_at: datetime

    @classmethod
    def from_domain(cls, user: User) -> "UserOut":
        return cls(id=user.id, name=user.name, email=user.email, role=user.role, created_at=user.created_at)


class SessionOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --- Catálogo ----------------------------------------------------------------


class CategoryOut(BaseModel):
    id: int
    name: str
    description: str
    icon: str

    @classmethod
    def from_domain(cls, c: Category) -> "CategoryOut":
        return cls(id=c.id, name=c.name, description=c.description, icon=c.icon)


class FactorIn(BaseModel):
    category_id: int = Field(gt=0)
    name: str = Field(min_length=2, max_length=100)
    unit: str = Field(min_length=1, max_length=20)
    kg_co2_per_unit: Decimal = Field(ge=0, le=10000, decimal_places=4)
    source: str = Field(min_length=2, max_length=200)
    active: bool = True

    @field_validator("name", "unit", "source", mode="before")
    @classmethod
    def strip_text(cls, value):
        return _strip(value)


class FactorOut(BaseModel):
    id: int
    category_id: int
    category_name: str
    name: str
    unit: str
    kg_co2_per_unit: float
    source: str
    active: bool

    @classmethod
    def from_domain(cls, f: EmissionFactor) -> "FactorOut":
        return cls(
            id=f.id,
            category_id=f.category_id,
            category_name=f.category_name,
            name=f.name,
            unit=f.unit,
            kg_co2_per_unit=float(f.kg_co2_per_unit),
            source=f.source,
            active=f.active,
        )


# --- Actividades -------------------------------------------------------------


class ActivityIn(BaseModel):
    factor_id: int = Field(gt=0)
    quantity: Decimal = Field(ge=MIN_QUANTITY, le=MAX_QUANTITY, decimal_places=2)
    date: Date
    note: str | None = Field(default=None, max_length=255)

    @field_validator("note", mode="before")
    @classmethod
    def empty_note_is_none(cls, value):
        value = _strip(value)
        return value or None

    @field_validator("date")
    @classmethod
    def not_in_future(cls, value: Date) -> Date:
        if value > today_colombia() or value.year < 2020:
            raise ValueError("fecha inválida")
        return value


class ActivityOut(BaseModel):
    id: int
    factor_id: int
    factor_name: str
    category_id: int
    category_name: str
    unit: str
    quantity: float
    co2_kg: float
    date: Date
    note: str | None
    created_at: datetime

    @classmethod
    def from_domain(cls, a: Activity) -> "ActivityOut":
        return cls(
            id=a.id,
            factor_id=a.factor_id,
            factor_name=a.factor_name,
            category_id=a.category_id,
            category_name=a.category_name,
            unit=a.unit,
            quantity=float(a.quantity),
            co2_kg=float(a.co2_kg),
            date=a.date,
            note=a.note,
            created_at=a.created_at,
        )


class ActivityPageOut(BaseModel):
    items: list[ActivityOut]
    total: int
    page: int
    page_size: int

    @classmethod
    def from_domain(cls, p: ActivityPage) -> "ActivityPageOut":
        return cls(
            items=[ActivityOut.from_domain(a) for a in p.items], total=p.total, page=p.page, page_size=p.page_size
        )


# --- Estadísticas ------------------------------------------------------------


class CategoryTotalOut(BaseModel):
    category_id: int
    category_name: str
    co2_kg: float


class MonthTotalOut(BaseModel):
    month: str
    co2_kg: float


class SummaryOut(BaseModel):
    date_from: Date
    date_to: Date
    total_co2_kg: float
    activity_count: int
    by_category: list[CategoryTotalOut]
    by_month: list[MonthTotalOut]
    current_month_co2_kg: float
    previous_month_co2_kg: float
    change_percentage: float | None
    top_category: str | None
    recommendations: list[str]

    @classmethod
    def from_domain(cls, s: Summary) -> "SummaryOut":
        return cls(
            date_from=s.date_from,
            date_to=s.date_to,
            total_co2_kg=float(s.total_co2_kg),
            activity_count=s.activity_count,
            by_category=[
                CategoryTotalOut(category_id=c.category_id, category_name=c.category_name, co2_kg=float(c.co2_kg))
                for c in s.by_category
            ],
            by_month=[MonthTotalOut(month=m.month, co2_kg=float(m.co2_kg)) for m in s.by_month],
            current_month_co2_kg=float(s.current_month_co2_kg),
            previous_month_co2_kg=float(s.previous_month_co2_kg),
            change_percentage=s.change_percentage,
            top_category=s.top_category,
            recommendations=s.recommendations,
        )


# --- Retos -------------------------------------------------------------------


class ChallengeIn(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=5, max_length=255)
    category_id: int = Field(gt=0)
    max_co2_kg: Decimal = Field(ge=0, le=10000, decimal_places=2)
    duration_days: int = Field(ge=1, le=90)
    active: bool = True

    @field_validator("title", "description", mode="before")
    @classmethod
    def strip_text(cls, value):
        return _strip(value)


class ChallengeOut(BaseModel):
    id: int
    title: str
    description: str
    category_id: int
    category_name: str
    max_co2_kg: float
    duration_days: int
    active: bool

    @classmethod
    def from_domain(cls, c: Challenge) -> "ChallengeOut":
        return cls(
            id=c.id,
            title=c.title,
            description=c.description,
            category_id=c.category_id,
            category_name=c.category_name,
            max_co2_kg=float(c.max_co2_kg),
            duration_days=c.duration_days,
            active=c.active,
        )


class UserChallengeOut(BaseModel):
    id: int
    challenge: ChallengeOut
    start_date: Date
    end_date: Date
    status: ChallengeStatus
    emitted_co2_kg: float
    progress_percentage: float

    @classmethod
    def from_domain(cls, uc: UserChallenge) -> "UserChallengeOut":
        return cls(
            id=uc.id,
            challenge=ChallengeOut.from_domain(uc.challenge),
            start_date=uc.start_date,
            end_date=uc.end_date,
            status=uc.status,
            emitted_co2_kg=float(uc.emitted_co2_kg),
            progress_percentage=uc.progress_percentage,
        )


class HealthOut(BaseModel):
    status: str
