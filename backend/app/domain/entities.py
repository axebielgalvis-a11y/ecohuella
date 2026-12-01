"""Entidades del dominio de EcoHuella

Este módulo no depende de FastAPI ni de psycopg, solo de Python estándar
"""

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from enum import Enum

# Colombia no tiene horario de verano, por eso basta un desfase fijo de UTC-5
COLOMBIA_TZ = timezone(timedelta(hours=-5))

MIN_QUANTITY = Decimal("0.01")
MAX_QUANTITY = Decimal("100000")


class Role(str, Enum):
    USER = "user"
    ADMIN = "admin"


class ChallengeStatus(str, Enum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


def now_colombia() -> datetime:
    """Hora actual de Colombia sin zona horaria, que es como se guarda en la base de datos"""
    return datetime.now(COLOMBIA_TZ).replace(tzinfo=None, microsecond=0)


def today_colombia() -> date:
    return now_colombia().date()


@dataclass(frozen=True)
class User:
    id: int
    name: str
    email: str
    role: Role
    created_at: datetime


@dataclass(frozen=True)
class UserCredentials:
    """Usuario con su hash, solo lo usa el caso de uso de inicio de sesión"""

    user: User
    password_hash: str


@dataclass(frozen=True)
class Category:
    id: int
    name: str
    description: str
    icon: str


@dataclass(frozen=True)
class EmissionFactor:
    id: int
    category_id: int
    category_name: str
    name: str
    unit: str
    kg_co2_per_unit: Decimal
    source: str
    active: bool


@dataclass(frozen=True)
class NewEmissionFactor:
    category_id: int
    name: str
    unit: str
    kg_co2_per_unit: Decimal
    source: str
    active: bool = True


@dataclass(frozen=True)
class NewActivity:
    """Actividad que llega del usuario, todavía sin el CO2 calculado"""

    factor_id: int
    quantity: Decimal
    date: date
    note: str | None = None


@dataclass(frozen=True)
class Activity:
    id: int
    user_id: int
    factor_id: int
    factor_name: str
    category_id: int
    category_name: str
    unit: str
    quantity: Decimal
    co2_kg: Decimal
    date: date
    note: str | None
    created_at: datetime


@dataclass(frozen=True)
class ActivityFilters:
    category_id: int | None = None
    date_from: date | None = None
    date_to: date | None = None
    page: int = 1
    page_size: int = 20


@dataclass(frozen=True)
class ActivityPage:
    items: list[Activity]
    total: int
    page: int
    page_size: int


@dataclass(frozen=True)
class CategoryTotal:
    category_id: int
    category_name: str
    co2_kg: Decimal


@dataclass(frozen=True)
class MonthTotal:
    month: str  # Formato AAAA-MM
    co2_kg: Decimal


@dataclass(frozen=True)
class Summary:
    date_from: date
    date_to: date
    total_co2_kg: Decimal
    activity_count: int
    by_category: list[CategoryTotal]
    by_month: list[MonthTotal]
    current_month_co2_kg: Decimal
    previous_month_co2_kg: Decimal
    change_percentage: float | None
    top_category: str | None
    recommendations: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Challenge:
    id: int
    title: str
    description: str
    category_id: int
    category_name: str
    max_co2_kg: Decimal
    duration_days: int
    active: bool


@dataclass(frozen=True)
class NewChallenge:
    title: str
    description: str
    category_id: int
    max_co2_kg: Decimal
    duration_days: int
    active: bool = True


@dataclass(frozen=True)
class UserChallenge:
    id: int
    user_id: int
    challenge: Challenge
    start_date: date
    end_date: date
    status: ChallengeStatus
    emitted_co2_kg: Decimal = Decimal("0")

    @property
    def progress_percentage(self) -> float:
        """Porcentaje de la meta de emisiones consumido, 100 o más significa que se superó"""
        if self.challenge.max_co2_kg == 0:
            return 100.0 if self.emitted_co2_kg > 0 else 0.0
        return round(float(self.emitted_co2_kg * 100 / self.challenge.max_co2_kg), 1)
