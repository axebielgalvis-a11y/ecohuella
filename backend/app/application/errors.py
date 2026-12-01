class EmailAlreadyRegisteredError(Exception):
    """Ya existe una cuenta con ese correo"""


class InvalidCredentialsError(Exception):
    """Correo o contraseña incorrectos"""


class InvalidTokenError(Exception):
    """El token no existe, está vencido o no es válido"""


class ForbiddenError(Exception):
    """El usuario no tiene permisos para la acción"""


class ActivityNotFoundError(Exception):
    """La actividad no existe o pertenece a otro usuario"""


class FactorNotFoundError(Exception):
    """El factor de emisión no existe"""


class FactorInactiveError(Exception):
    """El factor de emisión está desactivado y no se puede usar en nuevas actividades"""


class CategoryNotFoundError(Exception):
    """La categoría no existe"""


class ChallengeNotFoundError(Exception):
    """El reto no existe o no está activo"""


class ChallengeAlreadyJoinedError(Exception):
    """El usuario ya tiene ese reto en curso"""


class FutureDateError(Exception):
    """La fecha de la actividad está en el futuro"""
