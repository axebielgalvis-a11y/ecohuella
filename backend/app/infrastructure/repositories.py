"""Repositorios con psycopg y SQL directo, todas las consultas usan parámetros"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import psycopg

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

# --- Usuarios ----------------------------------------------------------------


def _to_user(row: dict) -> User:
    return User(id=row["id"], name=row["name"], email=row["email"], role=Role(row["role"]), created_at=row["created_at"])


class PostgresUserRepository:
    def __init__(self, conn: psycopg.Connection):
        self._conn = conn

    def get(self, user_id: int) -> User | None:
        row = self._conn.execute(
            "SELECT id, name, email, role, created_at FROM users WHERE id = %s", (user_id,)
        ).fetchone()
        return _to_user(row) if row else None

    def get_credentials(self, email: str) -> UserCredentials | None:
        row = self._conn.execute(
            "SELECT id, name, email, role, created_at, password_hash FROM users WHERE email = %s", (email,)
        ).fetchone()
        return UserCredentials(user=_to_user(row), password_hash=row["password_hash"]) if row else None

    def email_exists(self, email: str) -> bool:
        return self._conn.execute("SELECT 1 FROM users WHERE email = %s", (email,)).fetchone() is not None

    def create(self, name: str, email: str, password_hash: str, role: Role) -> User:
        row = self._conn.execute(
            """
            INSERT INTO users (name, email, password_hash, role) VALUES (%s, %s, %s, %s)
            RETURNING id, name, email, role, created_at
            """,
            (name, email, password_hash, role.value),
        ).fetchone()
        return _to_user(row)


# --- Catálogo ----------------------------------------------------------------

FACTOR_SELECT = """
    SELECT f.id, f.category_id, c.name AS category_name, f.name, f.unit,
           f.kg_co2_per_unit, f.source, f.active
      FROM emission_factors f
      JOIN categories c ON c.id = f.category_id
"""


class PostgresCatalogRepository:
    def __init__(self, conn: psycopg.Connection):
        self._conn = conn

    def list_categories(self) -> list[Category]:
        rows = self._conn.execute("SELECT id, name, description, icon FROM categories ORDER BY id").fetchall()
        return [Category(**row) for row in rows]

    def category_exists(self, category_id: int) -> bool:
        return self._conn.execute("SELECT 1 FROM categories WHERE id = %s", (category_id,)).fetchone() is not None

    def list_factors(self, category_id: int | None, include_inactive: bool) -> list[EmissionFactor]:
        rows = self._conn.execute(
            FACTOR_SELECT
            + """
             WHERE (%(category_id)s::int IS NULL OR f.category_id = %(category_id)s)
               AND (%(include_inactive)s OR f.active)
             ORDER BY f.category_id, f.name
            """,
            {"category_id": category_id, "include_inactive": include_inactive},
        ).fetchall()
        return [EmissionFactor(**row) for row in rows]

    def get_factor(self, factor_id: int) -> EmissionFactor | None:
        row = self._conn.execute(FACTOR_SELECT + " WHERE f.id = %s", (factor_id,)).fetchone()
        return EmissionFactor(**row) if row else None

    def create_factor(self, factor: NewEmissionFactor) -> EmissionFactor:
        row = self._conn.execute(
            """
            INSERT INTO emission_factors (category_id, name, unit, kg_co2_per_unit, source, active)
            VALUES (%s, %s, %s, %s, %s, %s) RETURNING id
            """,
            (factor.category_id, factor.name, factor.unit, factor.kg_co2_per_unit, factor.source, factor.active),
        ).fetchone()
        return self.get_factor(row["id"])  # type: ignore[return-value]

    def update_factor(self, factor_id: int, factor: NewEmissionFactor) -> EmissionFactor | None:
        row = self._conn.execute(
            """
            UPDATE emission_factors
               SET category_id = %s, name = %s, unit = %s, kg_co2_per_unit = %s, source = %s, active = %s
             WHERE id = %s
            RETURNING id
            """,
            (factor.category_id, factor.name, factor.unit, factor.kg_co2_per_unit, factor.source, factor.active,
             factor_id),
        ).fetchone()
        return self.get_factor(row["id"]) if row else None


# --- Actividades -------------------------------------------------------------

ACTIVITY_SELECT = """
    SELECT a.id, a.user_id, a.factor_id, f.name AS factor_name, f.category_id, c.name AS category_name,
           f.unit, a.quantity, a.co2_kg, a.date, a.note, a.created_at
      FROM activities a
      JOIN emission_factors f ON f.id = a.factor_id
      JOIN categories c ON c.id = f.category_id
"""


class PostgresActivityRepository:
    def __init__(self, conn: psycopg.Connection):
        self._conn = conn

    def create(self, user_id: int, activity: NewActivity, co2_kg: Decimal) -> Activity:
        row = self._conn.execute(
            """
            INSERT INTO activities (user_id, factor_id, quantity, co2_kg, date, note)
            VALUES (%s, %s, %s, %s, %s, %s) RETURNING id
            """,
            (user_id, activity.factor_id, activity.quantity, co2_kg, activity.date, activity.note),
        ).fetchone()
        return self.get(user_id, row["id"])  # type: ignore[return-value]

    def get(self, user_id: int, activity_id: int) -> Activity | None:
        row = self._conn.execute(
            ACTIVITY_SELECT + " WHERE a.id = %s AND a.user_id = %s", (activity_id, user_id)
        ).fetchone()
        return Activity(**row) if row else None

    def list(self, user_id: int, filters: ActivityFilters) -> ActivityPage:
        where = """
             WHERE a.user_id = %(user_id)s
               AND (%(category_id)s::int IS NULL OR f.category_id = %(category_id)s)
               AND (%(date_from)s::date IS NULL OR a.date >= %(date_from)s)
               AND (%(date_to)s::date IS NULL OR a.date <= %(date_to)s)
        """
        params = {
            "user_id": user_id,
            "category_id": filters.category_id,
            "date_from": filters.date_from,
            "date_to": filters.date_to,
            "limit": filters.page_size,
            "offset": (filters.page - 1) * filters.page_size,
        }
        total = self._conn.execute(
            "SELECT COUNT(*) AS total FROM activities a JOIN emission_factors f ON f.id = a.factor_id" + where,
            params,
        ).fetchone()["total"]
        rows = self._conn.execute(
            ACTIVITY_SELECT + where + " ORDER BY a.date DESC, a.id DESC LIMIT %(limit)s OFFSET %(offset)s",
            params,
        ).fetchall()
        return ActivityPage(
            items=[Activity(**row) for row in rows], total=total, page=filters.page, page_size=filters.page_size
        )

    def update(self, user_id: int, activity_id: int, activity: NewActivity, co2_kg: Decimal) -> Activity | None:
        row = self._conn.execute(
            """
            UPDATE activities SET factor_id = %s, quantity = %s, co2_kg = %s, date = %s, note = %s
             WHERE id = %s AND user_id = %s
            RETURNING id
            """,
            (activity.factor_id, activity.quantity, co2_kg, activity.date, activity.note, activity_id, user_id),
        ).fetchone()
        return self.get(user_id, row["id"]) if row else None

    def delete(self, user_id: int, activity_id: int) -> bool:
        cur = self._conn.execute("DELETE FROM activities WHERE id = %s AND user_id = %s", (activity_id, user_id))
        return cur.rowcount > 0

    def totals_by_category(self, user_id: int, date_from: date, date_to: date) -> list[CategoryTotal]:
        # Se incluyen todas las categorías, aunque no tengan actividades, para que las gráficas sean estables
        rows = self._conn.execute(
            """
            SELECT c.id AS category_id, c.name AS category_name, COALESCE(SUM(a.co2_kg), 0) AS co2_kg
              FROM categories c
              LEFT JOIN emission_factors f ON f.category_id = c.id
              LEFT JOIN activities a ON a.factor_id = f.id AND a.user_id = %s AND a.date BETWEEN %s AND %s
             GROUP BY c.id, c.name
             ORDER BY c.id
            """,
            (user_id, date_from, date_to),
        ).fetchall()
        return [CategoryTotal(**row) for row in rows]

    def totals_by_month(self, user_id: int, date_from: date, date_to: date) -> list[MonthTotal]:
        rows = self._conn.execute(
            """
            SELECT TO_CHAR(date, 'YYYY-MM') AS month, SUM(co2_kg) AS co2_kg
              FROM activities
             WHERE user_id = %s AND date BETWEEN %s AND %s
             GROUP BY 1 ORDER BY 1
            """,
            (user_id, date_from, date_to),
        ).fetchall()
        return [MonthTotal(**row) for row in rows]

    def count(self, user_id: int, date_from: date, date_to: date) -> int:
        return self._conn.execute(
            "SELECT COUNT(*) AS n FROM activities WHERE user_id = %s AND date BETWEEN %s AND %s",
            (user_id, date_from, date_to),
        ).fetchone()["n"]

    def total_in_category(self, user_id: int, category_id: int, date_from: date, date_to: date) -> Decimal:
        return self._conn.execute(
            """
            SELECT COALESCE(SUM(a.co2_kg), 0) AS total
              FROM activities a
              JOIN emission_factors f ON f.id = a.factor_id
             WHERE a.user_id = %s AND f.category_id = %s AND a.date BETWEEN %s AND %s
            """,
            (user_id, category_id, date_from, date_to),
        ).fetchone()["total"]


# --- Retos -------------------------------------------------------------------

CHALLENGE_COLUMNS = """
    ch.id, ch.title, ch.description, ch.category_id, c.name AS category_name,
    ch.max_co2_kg, ch.duration_days, ch.active
"""


def _to_challenge(row: dict) -> Challenge:
    return Challenge(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        category_id=row["category_id"],
        category_name=row["category_name"],
        max_co2_kg=row["max_co2_kg"],
        duration_days=row["duration_days"],
        active=row["active"],
    )


class PostgresChallengeRepository:
    def __init__(self, conn: psycopg.Connection):
        self._conn = conn

    def list(self, include_inactive: bool) -> list[Challenge]:
        rows = self._conn.execute(
            f"""
            SELECT {CHALLENGE_COLUMNS} FROM challenges ch JOIN categories c ON c.id = ch.category_id
             WHERE %s OR ch.active ORDER BY ch.id
            """,
            (include_inactive,),
        ).fetchall()
        return [_to_challenge(row) for row in rows]

    def get(self, challenge_id: int) -> Challenge | None:
        row = self._conn.execute(
            f"SELECT {CHALLENGE_COLUMNS} FROM challenges ch JOIN categories c ON c.id = ch.category_id"
            " WHERE ch.id = %s",
            (challenge_id,),
        ).fetchone()
        return _to_challenge(row) if row else None

    def create(self, challenge: NewChallenge) -> Challenge:
        row = self._conn.execute(
            """
            INSERT INTO challenges (title, description, category_id, max_co2_kg, duration_days, active)
            VALUES (%s, %s, %s, %s, %s, %s) RETURNING id
            """,
            (challenge.title, challenge.description, challenge.category_id, challenge.max_co2_kg,
             challenge.duration_days, challenge.active),
        ).fetchone()
        return self.get(row["id"])  # type: ignore[return-value]

    def update(self, challenge_id: int, challenge: NewChallenge) -> Challenge | None:
        row = self._conn.execute(
            """
            UPDATE challenges
               SET title = %s, description = %s, category_id = %s, max_co2_kg = %s, duration_days = %s, active = %s
             WHERE id = %s
            RETURNING id
            """,
            (challenge.title, challenge.description, challenge.category_id, challenge.max_co2_kg,
             challenge.duration_days, challenge.active, challenge_id),
        ).fetchone()
        return self.get(row["id"]) if row else None

    def list_for_user(self, user_id: int) -> list[UserChallenge]:
        rows = self._conn.execute(
            f"""
            SELECT uc.id AS enrollment_id, uc.user_id, uc.start_date, uc.end_date, uc.status, {CHALLENGE_COLUMNS}
              FROM user_challenges uc
              JOIN challenges ch ON ch.id = uc.challenge_id
              JOIN categories c ON c.id = ch.category_id
             WHERE uc.user_id = %s
             ORDER BY (uc.status = 'in_progress') DESC, uc.start_date DESC, uc.id DESC
            """,
            (user_id,),
        ).fetchall()
        return [
            UserChallenge(
                id=row["enrollment_id"],
                user_id=row["user_id"],
                challenge=_to_challenge(row),
                start_date=row["start_date"],
                end_date=row["end_date"],
                status=ChallengeStatus(row["status"]),
            )
            for row in rows
        ]

    def enroll(self, user_id: int, challenge_id: int, start_date: date, end_date: date) -> UserChallenge:
        row = self._conn.execute(
            """
            INSERT INTO user_challenges (user_id, challenge_id, start_date, end_date)
            VALUES (%s, %s, %s, %s) RETURNING id
            """,
            (user_id, challenge_id, start_date, end_date),
        ).fetchone()
        return next(uc for uc in self.list_for_user(user_id) if uc.id == row["id"])

    def update_status(self, enrollment_id: int, status: ChallengeStatus) -> None:
        self._conn.execute("UPDATE user_challenges SET status = %s WHERE id = %s", (status.value, enrollment_id))
