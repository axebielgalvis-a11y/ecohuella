"""Casos de uso de EcoHuella"""

from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal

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
from app.application.ports import (
    ActivityRepository,
    CatalogRepository,
    ChallengeRepository,
    PasswordHasher,
    TokenService,
    UserRepository,
)
from app.domain.carbon import calculate_co2, change_percentage, evaluate_challenge, recommendations_for
from app.domain.entities import (
    Activity,
    ActivityFilters,
    ActivityPage,
    Category,
    Challenge,
    ChallengeStatus,
    EmissionFactor,
    MonthTotal,
    NewActivity,
    NewChallenge,
    NewEmissionFactor,
    Role,
    Summary,
    User,
    UserChallenge,
    today_colombia,
)

MONTHS_IN_SUMMARY = 6


# --- Autenticación -----------------------------------------------------------


@dataclass(frozen=True)
class Session:
    token: str
    user: User


class RegisterUser:
    """RF-01: crea una cuenta con rol de usuario y la contraseña cifrada"""

    def __init__(self, users: UserRepository, hasher: PasswordHasher):
        self._users = users
        self._hasher = hasher

    def execute(self, name: str, email: str, password: str) -> User:
        email = email.strip().lower()
        if self._users.email_exists(email):
            raise EmailAlreadyRegisteredError()
        return self._users.create(name.strip(), email, self._hasher.hash(password), Role.USER)


class LoginUser:
    """RF-02: valida las credenciales y entrega un token JWT"""

    def __init__(self, users: UserRepository, hasher: PasswordHasher, tokens: TokenService):
        self._users = users
        self._hasher = hasher
        self._tokens = tokens

    def execute(self, email: str, password: str) -> Session:
        credentials = self._users.get_credentials(email.strip().lower())
        # Mismo error si el correo no existe o la contraseña falla, así no se revela qué cuentas existen
        if credentials is None or not self._hasher.verify(password, credentials.password_hash):
            raise InvalidCredentialsError()
        user = credentials.user
        return Session(token=self._tokens.create(user.id, user.role), user=user)


class GetCurrentUser:
    """RF-03: identifica al usuario a partir del token"""

    def __init__(self, users: UserRepository, tokens: TokenService):
        self._users = users
        self._tokens = tokens

    def execute(self, token: str) -> User:
        user = self._users.get(self._tokens.read_user_id(token))
        if user is None:
            raise InvalidTokenError()
        return user


def ensure_admin(user: User) -> None:
    """RN-07: solo los administradores gestionan factores y retos"""
    if user.role != Role.ADMIN:
        raise ForbiddenError()


# --- Catálogo ----------------------------------------------------------------


class ListCategories:
    """RF-04: categorías de emisión"""

    def __init__(self, catalog: CatalogRepository):
        self._catalog = catalog

    def execute(self) -> list[Category]:
        return self._catalog.list_categories()


class ListFactors:
    """RF-04 y RF-12: factores activos para los usuarios, todos para el administrador"""

    def __init__(self, catalog: CatalogRepository):
        self._catalog = catalog

    def execute(self, category_id: int | None = None, include_inactive: bool = False) -> list[EmissionFactor]:
        return self._catalog.list_factors(category_id, include_inactive)


class SaveFactor:
    """RF-12: crea o edita un factor de emisión, nunca se borra (RN-04)"""

    def __init__(self, catalog: CatalogRepository):
        self._catalog = catalog

    def execute(self, user: User, factor: NewEmissionFactor, factor_id: int | None = None) -> EmissionFactor:
        ensure_admin(user)
        if not self._catalog.category_exists(factor.category_id):
            raise CategoryNotFoundError()
        if factor_id is None:
            return self._catalog.create_factor(factor)
        updated = self._catalog.update_factor(factor_id, factor)
        if updated is None:
            raise FactorNotFoundError()
        return updated


# --- Actividades -------------------------------------------------------------


def _active_factor(catalog: CatalogRepository, factor_id: int) -> EmissionFactor:
    factor = catalog.get_factor(factor_id)
    if factor is None:
        raise FactorNotFoundError()
    if not factor.active:
        raise FactorInactiveError()
    return factor


def _ensure_not_future(day: date) -> None:
    if day > today_colombia():
        raise FutureDateError()


class CreateActivity:
    """RF-05: registra una actividad y calcula su CO2 en el backend (RN-01, RN-02, RN-04)"""

    def __init__(self, activities: ActivityRepository, catalog: CatalogRepository):
        self._activities = activities
        self._catalog = catalog

    def execute(self, user: User, activity: NewActivity) -> Activity:
        _ensure_not_future(activity.date)
        factor = _active_factor(self._catalog, activity.factor_id)
        co2 = calculate_co2(activity.quantity, factor.kg_co2_per_unit)
        return self._activities.create(user.id, activity, co2)


class ListActivities:
    """RF-06: historial del usuario, de la más reciente a la más antigua"""

    def __init__(self, activities: ActivityRepository):
        self._activities = activities

    def execute(self, user: User, filters: ActivityFilters) -> ActivityPage:
        return self._activities.list(user.id, filters)


class UpdateActivity:
    """RF-07: edita una actividad propia y recalcula el CO2 (RN-08)"""

    def __init__(self, activities: ActivityRepository, catalog: CatalogRepository):
        self._activities = activities
        self._catalog = catalog

    def execute(self, user: User, activity_id: int, activity: NewActivity) -> Activity:
        current = self._activities.get(user.id, activity_id)
        if current is None:
            raise ActivityNotFoundError()
        _ensure_not_future(activity.date)
        # Si el factor no cambia se permite editar aunque el factor ya esté inactivo
        if activity.factor_id == current.factor_id:
            factor = self._catalog.get_factor(activity.factor_id)
            if factor is None:
                raise FactorNotFoundError()
        else:
            factor = _active_factor(self._catalog, activity.factor_id)
        co2 = calculate_co2(activity.quantity, factor.kg_co2_per_unit)
        updated = self._activities.update(user.id, activity_id, activity, co2)
        if updated is None:
            raise ActivityNotFoundError()
        return updated


class DeleteActivity:
    """RF-08: elimina una actividad propia"""

    def __init__(self, activities: ActivityRepository):
        self._activities = activities

    def execute(self, user: User, activity_id: int) -> None:
        if not self._activities.delete(user.id, activity_id):
            raise ActivityNotFoundError()


# --- Estadísticas ------------------------------------------------------------


def _first_day_months_ago(day: date, months: int) -> date:
    year, month = day.year, day.month - months
    while month <= 0:
        month += 12
        year -= 1
    return date(year, month, 1)


def _month_keys(today: date, months: int) -> list[str]:
    return [_first_day_months_ago(today, n).strftime("%Y-%m") for n in range(months - 1, -1, -1)]


class GetSummary:
    """RF-09 y RF-10: huella del usuario, totales, variación mensual y recomendaciones"""

    def __init__(self, activities: ActivityRepository):
        self._activities = activities

    def execute(self, user: User, date_from: date | None = None, date_to: date | None = None) -> Summary:
        today = today_colombia()
        date_to = date_to or today
        date_from = date_from or date_to.replace(day=1)
        if date_from > date_to:
            date_from, date_to = date_to, date_from

        by_category = self._activities.totals_by_category(user.id, date_from, date_to)
        total = sum((c.co2_kg for c in by_category), Decimal("0"))
        count = self._activities.count(user.id, date_from, date_to)

        months_start = _first_day_months_ago(today, MONTHS_IN_SUMMARY - 1)
        stored = {m.month: m.co2_kg for m in self._activities.totals_by_month(user.id, months_start, today)}
        by_month = [MonthTotal(key, stored.get(key, Decimal("0"))) for key in _month_keys(today, MONTHS_IN_SUMMARY)]
        current, previous = by_month[-1].co2_kg, by_month[-2].co2_kg

        top = max(by_category, key=lambda c: c.co2_kg, default=None)
        top_category = top.category_name if top and top.co2_kg > 0 else None

        return Summary(
            date_from=date_from,
            date_to=date_to,
            total_co2_kg=total,
            activity_count=count,
            by_category=by_category,
            by_month=by_month,
            current_month_co2_kg=current,
            previous_month_co2_kg=previous,
            change_percentage=change_percentage(current, previous),
            top_category=top_category,
            recommendations=recommendations_for(top_category),
        )


# --- Retos -------------------------------------------------------------------


class ListChallenges:
    """RF-11 y RF-12: retos activos para los usuarios, todos para el administrador"""

    def __init__(self, challenges: ChallengeRepository):
        self._challenges = challenges

    def execute(self, include_inactive: bool = False) -> list[Challenge]:
        return self._challenges.list(include_inactive)


class SaveChallenge:
    """RF-12: crea o edita un reto"""

    def __init__(self, challenges: ChallengeRepository, catalog: CatalogRepository):
        self._challenges = challenges
        self._catalog = catalog

    def execute(self, user: User, challenge: NewChallenge, challenge_id: int | None = None) -> Challenge:
        ensure_admin(user)
        if not self._catalog.category_exists(challenge.category_id):
            raise CategoryNotFoundError()
        if challenge_id is None:
            return self._challenges.create(challenge)
        updated = self._challenges.update(challenge_id, challenge)
        if updated is None:
            raise ChallengeNotFoundError()
        return updated


class ListMyChallenges:
    """RF-11: retos del usuario con el progreso y el estado actualizados (RN-06)"""

    def __init__(self, challenges: ChallengeRepository, activities: ActivityRepository):
        self._challenges = challenges
        self._activities = activities

    def execute(self, user: User) -> list[UserChallenge]:
        today = today_colombia()
        result = []
        for enrollment in self._challenges.list_for_user(user.id):
            until = min(enrollment.end_date, today)
            emitted = self._activities.total_in_category(
                user.id, enrollment.challenge.category_id, enrollment.start_date, until
            )
            status = enrollment.status
            # Un reto ya cerrado no cambia de estado
            if status == ChallengeStatus.IN_PROGRESS:
                status = evaluate_challenge(emitted, enrollment.challenge.max_co2_kg, enrollment.end_date, today)
                if status != enrollment.status:
                    self._challenges.update_status(enrollment.id, status)
            result.append(replace(enrollment, status=status, emitted_co2_kg=emitted))
        return result


class JoinChallenge:
    """RF-11: inscribe al usuario en un reto activo (RN-05)"""

    def __init__(self, challenges: ChallengeRepository, activities: ActivityRepository):
        self._challenges = challenges
        self._my_challenges = ListMyChallenges(challenges, activities)

    def execute(self, user: User, challenge_id: int) -> UserChallenge:
        challenge = self._challenges.get(challenge_id)
        if challenge is None or not challenge.active:
            raise ChallengeNotFoundError()
        # Primero se actualizan los estados, así un reto vencido no impide volver a inscribirse
        for enrollment in self._my_challenges.execute(user):
            if enrollment.challenge.id == challenge_id and enrollment.status == ChallengeStatus.IN_PROGRESS:
                raise ChallengeAlreadyJoinedError()
        start = today_colombia()
        end = start + timedelta(days=challenge.duration_days - 1)
        return self._challenges.enroll(user.id, challenge_id, start, end)
