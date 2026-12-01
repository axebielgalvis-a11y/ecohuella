"""Rutas de la API, solo reciben, delegan en los casos de uso y responden"""

from datetime import date

from fastapi import APIRouter, Depends, Query, Response

from app.api import dependencies as deps
from app.api.schemas import (
    ActivityIn,
    ActivityOut,
    ActivityPageOut,
    CategoryOut,
    ChallengeIn,
    ChallengeOut,
    FactorIn,
    FactorOut,
    HealthOut,
    LoginIn,
    RegisterIn,
    SessionOut,
    SummaryOut,
    UserChallengeOut,
    UserOut,
)
from app.application.use_cases import (
    CreateActivity,
    DeleteActivity,
    GetSummary,
    JoinChallenge,
    ListActivities,
    ListCategories,
    ListChallenges,
    ListFactors,
    ListMyChallenges,
    LoginUser,
    RegisterUser,
    SaveChallenge,
    SaveFactor,
    UpdateActivity,
)
from app.domain.entities import ActivityFilters, NewActivity, NewChallenge, NewEmissionFactor, User

router = APIRouter()


def _new_activity(payload: ActivityIn) -> NewActivity:
    return NewActivity(factor_id=payload.factor_id, quantity=payload.quantity, date=payload.date, note=payload.note)


def _new_factor(payload: FactorIn) -> NewEmissionFactor:
    return NewEmissionFactor(**payload.model_dump())


def _new_challenge(payload: ChallengeIn) -> NewChallenge:
    return NewChallenge(**payload.model_dump())


@router.get("/health", response_model=HealthOut, tags=["Sistema"], summary="Estado de la API")
def health() -> HealthOut:
    return HealthOut(status="ok")


# --- Autenticación -----------------------------------------------------------


@router.post("/auth/register", response_model=UserOut, status_code=201, tags=["Autenticación"],
             summary="Crear una cuenta (RF-01)")
def register(payload: RegisterIn, use_case: RegisterUser = Depends(deps.get_register_user)) -> UserOut:
    return UserOut.from_domain(use_case.execute(payload.name, payload.email, payload.password))


@router.post("/auth/login", response_model=SessionOut, tags=["Autenticación"], summary="Iniciar sesión (RF-02)")
def login(payload: LoginIn, use_case: LoginUser = Depends(deps.get_login_user)) -> SessionOut:
    session = use_case.execute(payload.email, payload.password)
    return SessionOut(access_token=session.token, user=UserOut.from_domain(session.user))


@router.get("/auth/me", response_model=UserOut, tags=["Autenticación"], summary="Perfil del usuario (RF-03)")
def me(user: User = Depends(deps.get_current_user)) -> UserOut:
    return UserOut.from_domain(user)


# --- Catálogo ----------------------------------------------------------------


@router.get("/categories", response_model=list[CategoryOut], tags=["Catálogo"], summary="Categorías (RF-04)")
def list_categories(
    _: User = Depends(deps.get_current_user),
    use_case: ListCategories = Depends(deps.get_list_categories),
) -> list[CategoryOut]:
    return [CategoryOut.from_domain(c) for c in use_case.execute()]


@router.get("/factors", response_model=list[FactorOut], tags=["Catálogo"],
            summary="Factores de emisión activos (RF-04)")
def list_factors(
    category_id: int | None = Query(default=None, gt=0),
    _: User = Depends(deps.get_current_user),
    use_case: ListFactors = Depends(deps.get_list_factors),
) -> list[FactorOut]:
    return [FactorOut.from_domain(f) for f in use_case.execute(category_id)]


# --- Actividades -------------------------------------------------------------


@router.get("/activities", response_model=ActivityPageOut, tags=["Actividades"],
            summary="Historial del usuario (RF-06)")
def list_activities(
    category_id: int | None = Query(default=None, gt=0),
    date_from: date | None = None,
    date_to: date | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    user: User = Depends(deps.get_current_user),
    use_case: ListActivities = Depends(deps.get_list_activities),
) -> ActivityPageOut:
    filters = ActivityFilters(category_id, date_from, date_to, page, page_size)
    return ActivityPageOut.from_domain(use_case.execute(user, filters))


@router.post("/activities", response_model=ActivityOut, status_code=201, tags=["Actividades"],
             summary="Registrar actividad y calcular su CO₂ (RF-05)")
def create_activity(
    payload: ActivityIn,
    user: User = Depends(deps.get_current_user),
    use_case: CreateActivity = Depends(deps.get_create_activity),
) -> ActivityOut:
    return ActivityOut.from_domain(use_case.execute(user, _new_activity(payload)))


@router.put("/activities/{activity_id}", response_model=ActivityOut, tags=["Actividades"],
            summary="Editar actividad (RF-07)")
def update_activity(
    activity_id: int,
    payload: ActivityIn,
    user: User = Depends(deps.get_current_user),
    use_case: UpdateActivity = Depends(deps.get_update_activity),
) -> ActivityOut:
    return ActivityOut.from_domain(use_case.execute(user, activity_id, _new_activity(payload)))


@router.delete("/activities/{activity_id}", status_code=204, tags=["Actividades"],
               summary="Eliminar actividad (RF-08)")
def delete_activity(
    activity_id: int,
    user: User = Depends(deps.get_current_user),
    use_case: DeleteActivity = Depends(deps.get_delete_activity),
) -> Response:
    use_case.execute(user, activity_id)
    return Response(status_code=204)


# --- Estadísticas ------------------------------------------------------------


@router.get("/stats/summary", response_model=SummaryOut, tags=["Estadísticas"],
            summary="Huella del usuario y recomendaciones (RF-09, RF-10)")
def get_summary(
    date_from: date | None = None,
    date_to: date | None = None,
    user: User = Depends(deps.get_current_user),
    use_case: GetSummary = Depends(deps.get_summary),
) -> SummaryOut:
    return SummaryOut.from_domain(use_case.execute(user, date_from, date_to))


# --- Retos -------------------------------------------------------------------


@router.get("/challenges", response_model=list[ChallengeOut], tags=["Retos"], summary="Retos activos (RF-11)")
def list_challenges(
    _: User = Depends(deps.get_current_user),
    use_case: ListChallenges = Depends(deps.get_list_challenges),
) -> list[ChallengeOut]:
    return [ChallengeOut.from_domain(c) for c in use_case.execute()]


@router.get("/challenges/mine", response_model=list[UserChallengeOut], tags=["Retos"],
            summary="Mis retos con progreso (RF-11)")
def my_challenges(
    user: User = Depends(deps.get_current_user),
    use_case: ListMyChallenges = Depends(deps.get_list_my_challenges),
) -> list[UserChallengeOut]:
    return [UserChallengeOut.from_domain(uc) for uc in use_case.execute(user)]


@router.post("/challenges/{challenge_id}/join", response_model=UserChallengeOut, status_code=201, tags=["Retos"],
             summary="Unirse a un reto (RF-11)")
def join_challenge(
    challenge_id: int,
    user: User = Depends(deps.get_current_user),
    use_case: JoinChallenge = Depends(deps.get_join_challenge),
) -> UserChallengeOut:
    return UserChallengeOut.from_domain(use_case.execute(user, challenge_id))


# --- Administración (RF-12) --------------------------------------------------


@router.get("/admin/factors", response_model=list[FactorOut], tags=["Administración"],
            summary="Todos los factores, incluidos los inactivos")
def admin_list_factors(
    _: User = Depends(deps.get_admin_user),
    use_case: ListFactors = Depends(deps.get_list_factors),
) -> list[FactorOut]:
    return [FactorOut.from_domain(f) for f in use_case.execute(include_inactive=True)]


@router.post("/admin/factors", response_model=FactorOut, status_code=201, tags=["Administración"],
             summary="Crear factor de emisión")
def admin_create_factor(
    payload: FactorIn,
    user: User = Depends(deps.get_current_user),
    use_case: SaveFactor = Depends(deps.get_save_factor),
) -> FactorOut:
    return FactorOut.from_domain(use_case.execute(user, _new_factor(payload)))


@router.put("/admin/factors/{factor_id}", response_model=FactorOut, tags=["Administración"],
            summary="Editar o desactivar factor de emisión")
def admin_update_factor(
    factor_id: int,
    payload: FactorIn,
    user: User = Depends(deps.get_current_user),
    use_case: SaveFactor = Depends(deps.get_save_factor),
) -> FactorOut:
    return FactorOut.from_domain(use_case.execute(user, _new_factor(payload), factor_id))


@router.get("/admin/challenges", response_model=list[ChallengeOut], tags=["Administración"],
            summary="Todos los retos, incluidos los inactivos")
def admin_list_challenges(
    _: User = Depends(deps.get_admin_user),
    use_case: ListChallenges = Depends(deps.get_list_challenges),
) -> list[ChallengeOut]:
    return [ChallengeOut.from_domain(c) for c in use_case.execute(include_inactive=True)]


@router.post("/admin/challenges", response_model=ChallengeOut, status_code=201, tags=["Administración"],
             summary="Crear reto")
def admin_create_challenge(
    payload: ChallengeIn,
    user: User = Depends(deps.get_current_user),
    use_case: SaveChallenge = Depends(deps.get_save_challenge),
) -> ChallengeOut:
    return ChallengeOut.from_domain(use_case.execute(user, _new_challenge(payload)))


@router.put("/admin/challenges/{challenge_id}", response_model=ChallengeOut, tags=["Administración"],
            summary="Editar o desactivar reto")
def admin_update_challenge(
    challenge_id: int,
    payload: ChallengeIn,
    user: User = Depends(deps.get_current_user),
    use_case: SaveChallenge = Depends(deps.get_save_challenge),
) -> ChallengeOut:
    return ChallengeOut.from_domain(use_case.execute(user, _new_challenge(payload), challenge_id))
