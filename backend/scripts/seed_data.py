"""Prepara la base de datos para la demostración

1. Ejecuta database/schema.sql (tablas y catálogo inicial, no borra nada si ya existen)
2. Crea o actualiza la cuenta de administrador
3. Recrea la cuenta de demostración con unos 4 meses de actividades simuladas

Todas las actividades se guardan con el CO2 calculado por la misma regla del dominio (RN-01)

Uso, desde la carpeta backend y con las variables en el archivo .env:
    python -m scripts.seed_data
"""

import os
import random
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from app.domain.carbon import calculate_co2
from app.domain.entities import today_colombia
from app.infrastructure.config import BACKEND_DIR
from app.infrastructure.database import connect
from app.infrastructure.security import BcryptPasswordHasher

SCHEMA = Path(BACKEND_DIR).parent / "database" / "schema.sql"
DAYS = 120

# Rutina típica: factor, probabilidad de que ocurra en un día y rango de cantidad
ROUTINE = [
    ("Carro a gasolina", 0.45, (5, 30)),
    ("Bus o transporte público", 0.55, (6, 25)),
    ("Bicicleta o a pie", 0.35, (1, 8)),
    ("Electricidad (red Colombia)", 1.00, (4, 9)),
    ("Gas natural", 0.80, (0.3, 1.2)),
    ("Carne de res", 0.30, (0.15, 0.4)),
    ("Pollo", 0.40, (0.15, 0.35)),
    ("Comida vegetariana", 0.50, (1, 2)),
    ("Basura no reciclada", 0.70, (0.3, 1.2)),
    ("Residuos reciclados", 0.35, (0.2, 1.0)),
]


def _env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise SystemExit(f"Falta la variable {name} en el archivo .env")
    return value


def main() -> None:
    hasher = BcryptPasswordHasher()
    admin_email, demo_email = _env("SEED_ADMIN_EMAIL").lower(), _env("SEED_DEMO_EMAIL").lower()
    admin_password, demo_password = _env("SEED_ADMIN_PASSWORD"), _env("SEED_DEMO_PASSWORD")
    rng = random.Random(2026)
    today = today_colombia()

    with connect() as conn:
        conn.execute(SCHEMA.read_text(encoding="utf-8"))

        conn.execute(
            """
            INSERT INTO users (name, email, password_hash, role) VALUES ('Administrador', %s, %s, 'admin')
            ON CONFLICT (email) DO UPDATE SET password_hash = EXCLUDED.password_hash, role = 'admin'
            """,
            (admin_email, hasher.hash(admin_password)),
        )

        conn.execute("DELETE FROM users WHERE email = %s", (demo_email,))
        demo_id = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES ('Usuario Demo', %s, %s) RETURNING id",
            (demo_email, hasher.hash(demo_password)),
        ).fetchone()["id"]

        factors = {
            row["name"]: row
            for row in conn.execute("SELECT id, name, kg_co2_per_unit FROM emission_factors").fetchall()
        }

        rows = []
        for offset in range(DAYS, 0, -1):
            day = today - timedelta(days=offset)
            # Con el tiempo el usuario mejora sus hábitos y usa menos el carro
            improvement = 1 - 0.35 * (DAYS - offset) / DAYS
            for name, probability, (low, high) in ROUTINE:
                chance = probability * (improvement if name in ("Carro a gasolina", "Carne de res") else 1)
                if rng.random() > chance:
                    continue
                factor = factors[name]
                quantity = Decimal(str(round(rng.uniform(low, high), 2)))
                if quantity <= 0:
                    continue
                co2 = calculate_co2(quantity, factor["kg_co2_per_unit"])
                rows.append((demo_id, factor["id"], quantity, co2, day, None))

        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO activities (user_id, factor_id, quantity, co2_kg, date, note) VALUES (%s, %s, %s, %s, %s, %s)",
                rows,
            )

        energy_challenge = conn.execute(
            "SELECT id, duration_days FROM challenges WHERE title = 'Ahorro de energía'"
        ).fetchone()
        if energy_challenge:
            start = today - timedelta(days=5)
            conn.execute(
                "INSERT INTO user_challenges (user_id, challenge_id, start_date, end_date) VALUES (%s, %s, %s, %s)",
                (demo_id, energy_challenge["id"], start, start + timedelta(days=energy_challenge["duration_days"] - 1)),
            )

    print(f"Base de datos lista: administrador {admin_email}, demo {demo_email} con {len(rows)} actividades")


if __name__ == "__main__":
    main()
