# TASKS.md — EcoHuella

> **Etapa SDD:** planificación de tareas e implementación  
> **Propósito:** dividir el plan en tareas pequeñas, ordenadas y verificables

| Campo | Valor |
|---|---|
| Proyecto | EcoHuella |
| Versión | 1.0 |
| Responsables | [Integrante 1], [Integrante 2], [Integrante 3] |
| Fecha | 2026-11-30 |

## 1. Objetivo

Organizar la construcción de EcoHuella en tareas pequeñas y verificables, desde la preparación del repositorio y la base de datos hasta el despliegue en Render y la presentación, siguiendo lo definido en `CONSTITUTION.md`, `PROJECT_SPEC.md` y `PLAN.md`.

## 2. Reglas de ejecución

1. Leer `CONSTITUTION.md`, `PROJECT_SPEC.md` y `PLAN.md`.
2. Seguir el orden y las dependencias entre tareas.
3. Implementar una tarea verificable a la vez, en su rama `feature/*`.
4. No agregar funcionalidades no especificadas.
5. Ejecutar y registrar las pruebas disponibles.
6. Marcar una tarea completa solo con evidencia.

## 3. Estados

- **Pendiente:** aún no iniciada
- **En progreso:** en desarrollo
- **Bloqueada:** no puede continuar
- **En revisión:** requiere validación
- **Completada:** cumple el criterio y tiene evidencia

## 4. Fase 1 — Preparación

### T01 — Preparar repositorio y estructura

- **Objetivo:** dejar el repositorio listo con Git Flow y la estructura de carpetas de `PLAN.md`.
- **Requisitos relacionados:** RNF-02, RNF-04
- **Archivos afectados:** `docs/`, `backend/`, `frontend/`, `database/`, `.gitignore`, `backend/.env.example`, `frontend/.env.example`
- **Rama:** `main` (commit inicial) y `develop`
- **Dependencias:** ninguna
- **Responsable:** [Integrante 1]
- **Estado:** Completada

**Actividades:**

- [x] Crear el repositorio con `main` y `develop`.
- [x] Crear la estructura de carpetas, el `.gitignore` con `.env` y los `.env.example` sin valores reales.
- [x] Subir los documentos SDD a `docs/`.

**Criterio de finalización:** el repositorio tiene las ramas, la estructura completa y ningún archivo `.env`.

**Evidencia:** `git branch -a` y commit `chore: add SDD docs and project setup`.

### T02 — Crear base de datos en Neon y datos de prueba

- **Objetivo:** crear las tablas y el catálogo en Neon y cargar los datos de demostración.
- **Requisitos:** RF-04, RF-13, RNF-02
- **Archivos afectados:** `database/schema.sql`, `backend/scripts/seed_data.py`
- **Rama:** `feature/database-seed`
- **Dependencias:** T01
- **Responsable:** [Integrante 2]
- **Estado:** En progreso (el esquema y el script están probados en PostgreSQL local, falta crear el proyecto en Neon)

**Actividades:**

- [x] Escribir `schema.sql` con tablas, restricciones, índices y catálogo inicial.
- [x] Escribir `seed_data.py` para el administrador y el usuario demo.
- [ ] Crear el proyecto en Neon, ejecutar `schema.sql` en su editor SQL y correr `python -m scripts.seed_data`.
- [ ] Verificar en Neon que las 6 tablas tengan datos.

**Criterio de finalización:** las tablas existen en Neon con el catálogo, el administrador y el usuario demo con actividades.

**Evidencia:** captura de una consulta en el editor SQL de Neon.

## 5. Fase 2 — Desarrollo del núcleo

### T03 — Dominio y reglas de negocio

- **Objetivo:** implementar el cálculo de CO₂, la variación mensual, la evaluación de retos y las recomendaciones.
- **Módulo:** Actividades, Estadísticas, Retos
- **Requisitos:** RF-05, RF-09, RF-10, RF-11, RN-01, RN-06
- **Archivos afectados:** `backend/app/domain/`, `backend/tests/test_carbon.py`
- **Rama:** `feature/backend-api`
- **Dependencias:** T01
- **Responsable:** [Integrante 1]
- **Estado:** Completada

- [x] Crear las entidades del dominio.
- [x] Implementar `calculate_co2`, `change_percentage`, `evaluate_challenge` y `recommendations_for`.
- [x] Manejar entradas inválidas (cantidad ≤ 0).
- [x] Ejecutar las pruebas unitarias.

**Criterio de finalización:** 20 km × 0,192 = 3,84 kg, y un reto pasa a `failed` al superar la meta y a `completed` al terminar sin superarla.

**Evidencia:** `python -m pytest tests/test_carbon.py` en verde.

### T04 — API de autenticación, actividades, estadísticas, retos y administración

- **Objetivo:** construir los casos de uso, repositorios y endpoints de FastAPI.
- **Requisitos:** RF-01 a RF-12, RN-02 a RN-08
- **Archivos afectados:** `backend/app/application/`, `backend/app/infrastructure/`, `backend/app/api/`, `backend/tests/test_api.py`
- **Rama:** `feature/backend-api`
- **Dependencias:** T02, T03
- **Responsable:** [Integrante 1]
- **Estado:** Completada

- [x] Implementar los casos de uso y los repositorios con psycopg y consultas con parámetros.
- [x] Implementar registro, login y JWT con bcrypt y PyJWT.
- [x] Crear los endpoints de la tabla del README con validación de Pydantic y mensajes en español.
- [x] Probar los endpoints con datos válidos e inválidos.

**Criterio de finalización:** `POST /activities` guarda la actividad en la base con su CO₂, los datos inválidos se rechazan con 422 y los permisos se respetan.

**Evidencia:** `python -m pytest` en verde (CP-01 a CP-14) y `/docs`.

## 6. Fase 3 — Interfaz e integración

### T05 — Implementar interfaz

- **Objetivo:** crear en React con TypeScript las pantallas de entrar y crear cuenta, Mi huella, Registro diario, Retos y Catálogo, con la identidad visual del páramo.
- **Requisitos:** RF-01 a RF-12, RNF-03, RNF-05
- **Archivos afectados:** `frontend/src/`
- **Rama:** `feature/frontend`
- **Dependencias:** T04
- **Responsable:** [Integrante 3]
- **Estado:** Completada

- [x] Definir paleta, tipografías y estructura de pantallas.
- [x] Crear las pantallas en `routes` y los componentes reutilizables en `ui`.
- [x] Conectar los servicios de `lib/api` y manejar la sesión.
- [x] Mostrar errores comprensibles por campo y estados de carga.
- [x] Probar el recorrido del usuario en computador y celular.

**Criterio de finalización:** las vistas funcionan con React Router, las rutas protegidas exigen sesión, el panel de administración solo lo ve el administrador y `npm run build` termina sin errores.

**Evidencia:** capturas de las vistas.

### T06 — Integración y despliegue

- **Objetivo:** publicar la aplicación en Render conectada a Neon.
- **Archivos afectados:** `render.yaml`, `README.md`
- **Rama:** `release/1.0.0`
- **Dependencias:** T02, T04, T05
- **Responsable:** [Integrante 2]
- **Estado:** Pendiente

- [ ] Crear el Blueprint en Render desde el repositorio.
- [ ] Configurar `DATABASE_URL`, `JWT_SECRET`, `CORS_ORIGINS` y `VITE_API_URL`.
- [ ] Verificar el flujo completo desde la URL pública.

**Criterio de finalización:** el backend funciona como Web Service y el frontend como Static Site, y una actividad registrada desde la URL pública se guarda en Neon y aparece en el dashboard.

**Evidencia:** URL pública y capturas.

## 7. Fase 4 — Pruebas

### T07 — Ejecutar pruebas

- **Objetivo:** validar los criterios de aceptación.
- **Responsable:** [Equipo]
- **Estado:** En progreso (pruebas automáticas y recorrido local completos, falta repetirlas en Render)

- [x] Ejecutar casos normales.
- [x] Ejecutar casos de error.
- [x] Registrar resultados observados.
- [x] Comparar con los criterios de aceptación.
- [ ] Repetir el recorrido en la versión desplegada.

**Criterio de finalización:** CP-01 a CP-14 aprobados, CA-01 a CA-09 cumplidos en local y en la versión desplegada, sin errores críticos abiertos.

**Evidencia:** salida de `pytest` y matriz de pruebas.

## 8. Fase 5 — Documentación y entrega

### T08 — Documentación

- [x] Completar `README.md`.
- [x] Documentar instalación y ejecución.
- [x] Explicar funcionalidades y endpoints.
- [x] Registrar limitaciones conocidas.

**Estado:** Completada

### T09 — Entrega final

- [ ] Revisar todos los criterios de aceptación.
- [ ] Comprobar restricciones.
- [x] Organizar el repositorio y publicar la etiqueta `v1.0.0`.
- [ ] Preparar la demostración.
- [ ] Entregar evidencias.

**Estado:** En progreso

## 9. Registro de errores

| ID | Error | Tarea relacionada | Estado |
|---|---|---|---|
| BUG-01 | Los factores se mostraban con punto decimal (0.192) en lugar de coma | T05 | Resuelto: se formatean con `es-CO` |
| BUG-02 | En celular la flecha de comparación del inicio quedaba sola en una línea | T05 | Resuelto: el ícono va en línea con el texto |

## 10. Resumen de avance

| Tarea | Responsable | Estado | Evidencia |
|---|---|---|---|
| T01 | [Integrante 1] | Completada | Ramas `main` y `develop` |
| T02 | [Integrante 2] | En progreso | `schema.sql` y `seed_data.py` |
| T03 | [Integrante 1] | Completada | `tests/test_carbon.py` |
| T04 | [Integrante 1] | Completada | `tests/test_api.py` |
| T05 | [Integrante 3] | Completada | Capturas |
| T06 | [Integrante 2] | Pendiente | [URL pública] |
| T07 | [Equipo] | En progreso | Salida de pytest |
| T08 | [Equipo] | Completada | `README.md` |
| T09 | [Integrante 1] | En progreso | Etiqueta `v1.0.0` |

## 11. Checklist final

- [ ] Tareas obligatorias terminadas y comprobadas
- [x] Requisitos implementados
- [x] Restricciones respetadas
- [x] Pruebas documentadas
- [x] Errores críticos resueltos
- [ ] Aplicación desplegada
- [x] Código y documentación entregados

## 12. Cierre

- **Estado del proyecto:** En progreso (falta Neon y Render)
- **Tareas completadas:** 5 de 9
- **Pruebas ejecutadas:** 32 automáticas (31 sin base de datos y 1 de integración con PostgreSQL)
- **Errores pendientes:** 0
