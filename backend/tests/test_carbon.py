"""Pruebas unitarias de las reglas del dominio, sin base de datos"""

from datetime import date
from decimal import Decimal

import pytest

from app.domain.carbon import (
    GENERAL_RECOMMENDATION,
    calculate_co2,
    change_percentage,
    evaluate_challenge,
    recommendations_for,
)
from app.domain.entities import Challenge, ChallengeStatus, UserChallenge


def test_cp05_car_20_km_emits_3_84_kg():
    assert calculate_co2(Decimal("20"), Decimal("0.192")) == Decimal("3.8400")


def test_cp08_recalculation_with_10_km():
    assert calculate_co2(Decimal("10"), Decimal("0.192")) == Decimal("1.9200")


def test_zero_emission_factor():
    assert calculate_co2(Decimal("12.5"), Decimal("0")) == Decimal("0")


@pytest.mark.parametrize("quantity", [Decimal("0"), Decimal("-5")])
def test_quantity_must_be_positive(quantity):
    with pytest.raises(ValueError):
        calculate_co2(quantity, Decimal("0.192"))


def test_change_percentage():
    assert change_percentage(Decimal("80"), Decimal("100")) == -20.0
    assert change_percentage(Decimal("150"), Decimal("100")) == 50.0
    assert change_percentage(Decimal("10"), Decimal("0")) is None


END = date(2026, 11, 30)


def test_challenge_fails_as_soon_as_goal_is_exceeded():
    assert evaluate_challenge(Decimal("1.92"), Decimal("0"), END, date(2026, 11, 25)) == ChallengeStatus.FAILED


def test_challenge_in_progress_before_end():
    assert evaluate_challenge(Decimal("3"), Decimal("15"), END, date(2026, 11, 25)) == ChallengeStatus.IN_PROGRESS


def test_challenge_completed_after_end_without_exceeding():
    assert evaluate_challenge(Decimal("15"), Decimal("15"), END, date(2026, 12, 1)) == ChallengeStatus.COMPLETED


def test_recommendations_for_top_category():
    assert len(recommendations_for("Transporte")) == 3
    assert recommendations_for(None) == [GENERAL_RECOMMENDATION]


def test_progress_percentage():
    challenge = Challenge(1, "Ahorro", "desc", 2, "Energía", Decimal("15"), 30, True)
    enrollment = UserChallenge(1, 1, challenge, END, END, ChallengeStatus.IN_PROGRESS, Decimal("7.5"))
    assert enrollment.progress_percentage == 50.0
