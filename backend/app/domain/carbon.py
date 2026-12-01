"""Reglas de negocio de EcoHuella: cálculo de emisiones, retos y recomendaciones

Funciones puras, sin acceso a la base de datos, para poder probarlas de forma aislada
"""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from app.domain.entities import ChallengeStatus

CO2_PRECISION = Decimal("0.0001")


def calculate_co2(quantity: Decimal, kg_co2_per_unit: Decimal) -> Decimal:
    """RN-01: el CO2 de una actividad siempre es cantidad × factor, calculado en el backend"""
    if quantity <= 0:
        raise ValueError("La cantidad debe ser mayor que 0")
    if kg_co2_per_unit < 0:
        raise ValueError("El factor de emisión no puede ser negativo")
    return (quantity * kg_co2_per_unit).quantize(CO2_PRECISION, rounding=ROUND_HALF_UP)


def change_percentage(current: Decimal, previous: Decimal) -> float | None:
    """Variación del mes actual frente al anterior, None si el mes anterior no tiene emisiones"""
    if previous == 0:
        return None
    return round(float((current - previous) * 100 / previous), 1)


def evaluate_challenge(emitted: Decimal, max_co2_kg: Decimal, end_date: date, today: date) -> ChallengeStatus:
    """RN-06: un reto se incumple apenas se supera la meta y se cumple al terminar el periodo sin superarla"""
    if emitted > max_co2_kg:
        return ChallengeStatus.FAILED
    if today > end_date:
        return ChallengeStatus.COMPLETED
    return ChallengeStatus.IN_PROGRESS


# RF-10: recomendaciones según la categoría con más emisiones
RECOMMENDATIONS: dict[str, list[str]] = {
    "Transporte": [
        "Para trayectos cortos usa la bicicleta o camina, no generan emisiones",
        "Comparte el carro con compañeros que vayan en la misma dirección",
        "Prefiere el transporte público, emite cerca de la mitad que el carro por kilómetro",
    ],
    "Energía": [
        "Desconecta los aparatos que no estés usando, el modo espera también consume",
        "Cambia los bombillos por LED, gastan hasta 80% menos energía",
        "Aprovecha la luz natural y apaga las luces de los espacios vacíos",
    ],
    "Alimentación": [
        "Reemplaza la carne de res por pollo, huevos o legumbres algunos días de la semana",
        "Compra productos locales y de temporada",
        "Planea tus comidas para no desperdiciar alimentos",
    ],
    "Residuos": [
        "Separa los residuos aprovechables, reciclar emite mucho menos que enviar a relleno",
        "Lleva tu propia bolsa y botella reutilizable",
        "Haz compost con los residuos orgánicos",
    ],
}

GENERAL_RECOMMENDATION = "Registra tus actividades diarias para conocer tu huella y recibir recomendaciones"


def recommendations_for(top_category: str | None) -> list[str]:
    if top_category is None:
        return [GENERAL_RECOMMENDATION]
    return RECOMMENDATIONS.get(top_category, [GENERAL_RECOMMENDATION])
