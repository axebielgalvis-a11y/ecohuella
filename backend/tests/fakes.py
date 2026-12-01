"""Repositorios en memoria para probar la API sin base de datos"""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from decimal import Decimal

from app.domain.entities import (
    Activity,
    ActivityPage,
    Category,
    CategoryTotal,
    Challenge,
    ChallengeStatus,
    EmissionFactor,
    MonthTotal,
    Role,
    User,
    UserChallenge,
    UserCredentials,
)

NOW = datetime(2026, 11, 30, 10, 0)


class Store:
    def __init__(self):
        self.users: dict[int, tuple[User, str]] = {}
        self.categories = [
            Category(1, "Transporte", "Desplazamientos", "car"),
            Category(2, "Energía", "Hogar", "bolt"),
        ]
        self.factors = {
            1: EmissionFactor(1, 1, "Transporte", "Carro a gasolina", "km", Decimal("0.192"), "IPCC", True),
            2: EmissionFactor(2, 2, "Energía", "Electricidad (red Colombia)", "kWh", Decimal("0.126"), "UPME", True),
            3: EmissionFactor(3, 1, "Transporte", "Carro antiguo", "km", Decimal("0.300"), "IPCC", False),
        }
        self.activities: dict[int, Activity] = {}
        self.challenges = {
            1: Challenge(1, "Semana de movilidad limpia", "Sin emisiones", 1, "Transporte", Decimal("0"), 7, True),
        }
        self.enrollments: dict[int, UserChallenge] = {}


class FakeUsers:
    def __init__(self, store: Store):
        self.s = store

    def get(self, user_id):
        entry = self.s.users.get(user_id)
        return entry[0] if entry else None

    def get_credentials(self, email):
        for user, password_hash in self.s.users.values():
            if user.email == email:
                return UserCredentials(user, password_hash)
        return None

    def email_exists(self, email):
        return self.get_credentials(email) is not None

    def create(self, name, email, password_hash, role):
        user = User(len(self.s.users) + 1, name, email, role, NOW)
        self.s.users[user.id] = (user, password_hash)
        return user

    def make_admin(self, user_id):
        user, password_hash = self.s.users[user_id]
        self.s.users[user_id] = (replace(user, role=Role.ADMIN), password_hash)


class FakeCatalog:
    def __init__(self, store: Store):
        self.s = store

    def list_categories(self):
        return list(self.s.categories)

    def category_exists(self, category_id):
        return any(c.id == category_id for c in self.s.categories)

    def list_factors(self, category_id, include_inactive):
        return [
            f for f in self.s.factors.values()
            if (category_id is None or f.category_id == category_id) and (include_inactive or f.active)
        ]

    def get_factor(self, factor_id):
        return self.s.factors.get(factor_id)

    def _build(self, factor_id, factor):
        category = next(c for c in self.s.categories if c.id == factor.category_id)
        return EmissionFactor(factor_id, factor.category_id, category.name, factor.name, factor.unit,
                              factor.kg_co2_per_unit, factor.source, factor.active)

    def create_factor(self, factor):
        new = self._build(max(self.s.factors) + 1, factor)
        self.s.factors[new.id] = new
        return new

    def update_factor(self, factor_id, factor):
        if factor_id not in self.s.factors:
            return None
        self.s.factors[factor_id] = self._build(factor_id, factor)
        return self.s.factors[factor_id]


class FakeActivities:
    def __init__(self, store: Store):
        self.s = store

    def _build(self, activity_id, user_id, activity, co2):
        f = self.s.factors[activity.factor_id]
        return Activity(activity_id, user_id, f.id, f.name, f.category_id, f.category_name, f.unit,
                        activity.quantity, co2, activity.date, activity.note, NOW)

    def create(self, user_id, activity, co2_kg):
        new = self._build(len(self.s.activities) + 1, user_id, activity, co2_kg)
        self.s.activities[new.id] = new
        return new

    def get(self, user_id, activity_id):
        a = self.s.activities.get(activity_id)
        return a if a and a.user_id == user_id else None

    def list(self, user_id, filters):
        items = [
            a for a in self.s.activities.values()
            if a.user_id == user_id
            and (filters.category_id is None or a.category_id == filters.category_id)
            and (filters.date_from is None or a.date >= filters.date_from)
            and (filters.date_to is None or a.date <= filters.date_to)
        ]
        items.sort(key=lambda a: (a.date, a.id), reverse=True)
        start = (filters.page - 1) * filters.page_size
        return ActivityPage(items[start:start + filters.page_size], len(items), filters.page, filters.page_size)

    def update(self, user_id, activity_id, activity, co2_kg):
        if self.get(user_id, activity_id) is None:
            return None
        self.s.activities[activity_id] = self._build(activity_id, user_id, activity, co2_kg)
        return self.s.activities[activity_id]

    def delete(self, user_id, activity_id):
        if self.get(user_id, activity_id) is None:
            return False
        del self.s.activities[activity_id]
        return True

    def _mine(self, user_id, date_from, date_to):
        return [a for a in self.s.activities.values() if a.user_id == user_id and date_from <= a.date <= date_to]

    def totals_by_category(self, user_id, date_from, date_to):
        mine = self._mine(user_id, date_from, date_to)
        return [
            CategoryTotal(c.id, c.name, sum((a.co2_kg for a in mine if a.category_id == c.id), Decimal("0")))
            for c in self.s.categories
        ]

    def totals_by_month(self, user_id, date_from, date_to):
        totals: dict[str, Decimal] = {}
        for a in self._mine(user_id, date_from, date_to):
            key = a.date.strftime("%Y-%m")
            totals[key] = totals.get(key, Decimal("0")) + a.co2_kg
        return [MonthTotal(k, v) for k, v in sorted(totals.items())]

    def count(self, user_id, date_from, date_to):
        return len(self._mine(user_id, date_from, date_to))

    def total_in_category(self, user_id, category_id, date_from, date_to):
        return sum(
            (a.co2_kg for a in self._mine(user_id, date_from, date_to) if a.category_id == category_id), Decimal("0")
        )


class FakeChallenges:
    def __init__(self, store: Store):
        self.s = store

    def list(self, include_inactive):
        return [c for c in self.s.challenges.values() if include_inactive or c.active]

    def get(self, challenge_id):
        return self.s.challenges.get(challenge_id)

    def _build(self, challenge_id, c):
        category = next(cat for cat in self.s.categories if cat.id == c.category_id)
        return Challenge(challenge_id, c.title, c.description, c.category_id, category.name, c.max_co2_kg,
                         c.duration_days, c.active)

    def create(self, challenge):
        new = self._build(max(self.s.challenges) + 1, challenge)
        self.s.challenges[new.id] = new
        return new

    def update(self, challenge_id, challenge):
        if challenge_id not in self.s.challenges:
            return None
        self.s.challenges[challenge_id] = self._build(challenge_id, challenge)
        return self.s.challenges[challenge_id]

    def list_for_user(self, user_id):
        return [e for e in self.s.enrollments.values() if e.user_id == user_id]

    def enroll(self, user_id, challenge_id, start_date, end_date):
        new = UserChallenge(len(self.s.enrollments) + 1, user_id, self.s.challenges[challenge_id], start_date,
                            end_date, ChallengeStatus.IN_PROGRESS)
        self.s.enrollments[new.id] = new
        return new

    def update_status(self, enrollment_id, status):
        self.s.enrollments[enrollment_id] = replace(self.s.enrollments[enrollment_id], status=status)
