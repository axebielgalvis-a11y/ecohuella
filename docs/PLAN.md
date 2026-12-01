# PLAN.md — EcoHuella

> **Etapa SDD:** 4. Planificación  
> **Propósito:** explicar cómo se implementarán los requisitos aprobados.

| Campo | Valor |
|---|---|
| Proyecto | EcoHuella |
| Versión | 1.0 |
| Responsables | [Integrante 1], [Integrante 2], [Integrante 3] |
| Fecha | 2026-11-30 |
| Estado | En revisión |

## 1. Objetivo del plan

Construir EcoHuella como una aplicación web cliente-servidor: un frontend en React con TypeScript que consume una API REST en FastAPI, la cual autentica al usuario con JWT, calcula el CO₂ de cada actividad con los factores de emisión de la base de datos, evalúa los retos y guarda todo en PostgreSQL (Neon). El resultado es una app desplegada en Render donde el usuario registra actividades, ve su huella y sigue sus retos, y el administrador gestiona el catálogo.

## 2. Documentos de referencia

- `CONSTITUTION.md` — versión 1.0
- `PROJECT_SPEC.md` — versión 1.0
- Decisiones aprobadas en la clarificación: SQL directo con psycopg en lugar de un ORM, el esquema se administra con `database/schema.sql` desde el editor SQL de Neon, TypeScript en el frontend, autenticación propia con JWT y bcrypt, despliegue en Render, Git Flow con `main`, `develop`, ramas `feature/*` y `release/*`, commits en inglés.

## 3. Tecnologías y dependencias

| Tecnología | Uso | Versión acordada |
|---|---|---|
| Python | Backend y scripts | 3.13 |
| TypeScript | Frontend | 7.0 |
| PostgreSQL (Neon) | Base de datos | 17 |
| FastAPI | API REST | 0.165 |
| Uvicorn | Servidor de la API | 0.55 |
| Pydantic | Validación | 2.14 |
| psycopg | Conexión Python–PostgreSQL | 3.3 |
| PyJWT | Tokens JWT | 2.15 |
| bcrypt | Cifrado de contraseñas | 5.0 |
| python-dotenv | Variables de entorno en local | 1.2 |
| pytest + httpx | Pruebas | 9.2 |
| React | Interfaz web | 19.3 |
| React Router | Navegación | 7.18 |
| Axios | Peticiones HTTP | 1.21 |
| Recharts | Gráficas | 3.11 |
| Vite | Servidor de desarrollo y compilación | 8.3 |

Las versiones exactas quedan fijadas en `backend/requirements.txt` y `frontend/package-lock.json`.

## 4. Arquitectura técnica

- **Arquitectura:** cliente-servidor. Backend con Clean Architecture y frontend organizado por pantallas (`routes`), componentes (`ui`) y servicios (`lib`).
- **Justificación:** las reglas de negocio (CO₂, retos, recomendaciones) quedan aisladas en el dominio y se prueban sin base de datos. Cambiar la base de datos o el framework solo afecta las capas externas.
- **Capas del backend:**
  - `domain`: entidades y reglas puras (`carbon.py`).
  - `application`: casos de uso, interfaces (`ports.py`) y errores de negocio.
  - `infrastructure`: repositorios con psycopg, bcrypt, JWT y configuración.
  - `api`: rutas de FastAPI, esquemas de Pydantic, dependencias y manejo de errores.
- **Comunicación:** el frontend llama a la API por HTTPS con JSON y el encabezado `Authorization: Bearer <token>`. La API consulta Neon con SSL y consultas con parámetros.

## 5. Estructura de carpetas

```text
EcoHuella/
├── docs/
├── database/
│   └── schema.sql
├── backend/
│   ├── app/
│   │   ├── domain/            entities.py, carbon.py
│   │   ├── application/       use_cases.py, ports.py, errors.py
│   │   ├── infrastructure/    database.py, repositories.py, security.py, config.py
│   │   ├── api/               routes.py, schemas.py, dependencies.py, error_handlers.py
│   │   └── main.py
│   ├── scripts/seed_data.py
│   ├── tests/                 test_carbon.py, test_api.py, test_integration_db.py, fakes.py
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── main.tsx           Punto de entrada y fuentes
│   │   ├── router.tsx         Rutas y protección por sesión y rol
│   │   ├── styles.css         Identidad visual (paleta páramo)
│   │   ├── routes/
│   │   │   ├── auth/          AuthPage (entrar y crear cuenta)
│   │   │   ├── home/          HomePage, BudgetBar, MonthlyTrend, CategoryRanking
│   │   │   ├── activities/    ActivitiesPage, Composer, Journal
│   │   │   ├── challenges/    ChallengesPage
│   │   │   └── admin/         AdminPage, FactorsSection, ChallengesSection
│   │   ├── ui/                AppShell, Field, Icon, Loading, Ring, CategoryMark
│   │   ├── lib/               http, session, storage, errors, format, categories, types, api/
│   │   └── hooks/             useFetch
│   ├── package.json
│   └── .env.example
├── render.yaml
└── README.md
```

## 6. Módulos y responsabilidades

### Módulo 1 — Autenticación
- **Entradas:** nombre, correo, contraseña y token.
- **Procesamiento:** valida, cifra con bcrypt, firma y lee el JWT, verifica el rol.
- **Salidas:** usuario creado, token y usuario actual.
- **Requisitos:** RF-01, RF-02, RF-03, RN-07.

### Módulo 2 — Catálogo
- **Entradas:** categoría opcional y datos de un factor.
- **Procesamiento:** lista categorías y factores, crea, edita y desactiva factores.
- **Salidas:** listas de categorías y factores.
- **Requisitos:** RF-04, RF-12, RN-04.

### Módulo 3 — Actividades
- **Entradas:** factor, cantidad, fecha, nota y filtros.
- **Procesamiento:** valida la fecha y el factor, calcula el CO₂ con `calculate_co2`, guarda y consulta solo las actividades del usuario.
- **Salidas:** actividad guardada y páginas del historial.
- **Requisitos:** RF-05, RF-06, RF-07, RF-08, RN-01, RN-02, RN-03, RN-08.

### Módulo 4 — Estadísticas
- **Entradas:** usuario y rango de fechas.
- **Procesamiento:** suma por categoría y por mes, completa los meses sin datos con 0, calcula la variación y elige las recomendaciones.
- **Salidas:** resumen del dashboard.
- **Requisitos:** RF-09, RF-10.

### Módulo 5 — Retos
- **Entradas:** usuario, reto y datos de un reto nuevo.
- **Procesamiento:** inscribe, suma las emisiones de la categoría en el periodo, evalúa el estado con `evaluate_challenge` y lo guarda si cambió.
- **Salidas:** retos disponibles, inscripciones con progreso y estado.
- **Requisitos:** RF-11, RF-12, RN-05, RN-06.

### Módulo 6 — Datos de demostración
- **Entradas:** variables `SEED_*`.
- **Procesamiento:** ejecuta `schema.sql`, crea o actualiza el administrador y recrea el usuario demo con unos 120 días de actividades.
- **Salidas:** base lista para la presentación.
- **Requisitos:** RF-13.

## 7. Flujo técnico

Registro de una actividad:

1. El usuario llena el formulario y el frontend valida los campos.
2. Axios envía `POST /activities` con el token.
3. FastAPI valida el cuerpo con Pydantic e identifica al usuario con el token.
4. El caso de uso `CreateActivity` comprueba la fecha y que el factor exista y esté activo.
5. El dominio calcula `co2_kg = quantity × kg_co2_per_unit`.
6. El repositorio guarda la actividad en Neon y devuelve el registro completo.
7. El frontend muestra "Guardado" con el CO₂ y recarga el historial; el dashboard y los retos se actualizan al consultarlos.

## 8. Diseño de datos

| Dato | Tipo | Origen | Destino |
|---|---|---|---|
| Usuario | Registro | Formulario de registro | Tabla `users` |
| Token | Texto (JWT) | API | `localStorage` del navegador |
| Factor de emisión | Registro | `schema.sql` o panel de administración | Tabla `emission_factors` |
| Actividad | Registro | Formulario de actividades | Tabla `activities` |
| CO₂ calculado | Decimal | Dominio del backend | Columna `activities.co2_kg` |
| Inscripción a reto | Registro | Botón "Unirme" | Tabla `user_challenges` |
| Resumen | JSON | Consultas de agregación | Dashboard |

- **Persistencia:** PostgreSQL en Neon. El esquema se crea con `database/schema.sql`, que es idempotente (se puede ejecutar varias veces).
- **Validaciones:** Pydantic en la API, restricciones `CHECK`, `UNIQUE` y llaves foráneas en la base de datos, e índice único parcial para RN-05.

## 9. Diseño de interfaz

| Pantalla | Elementos | Funcionalidad |
|---|---|---|
| Login / Registro | Formulario, mensajes por campo | Crear cuenta e iniciar sesión |
| Mi huella | Frase con los kg del mes, barra de presupuesto por categoría, gráfica de área, ranking e ideas | Ver la huella del mes |
| Registro diario | Tarjetas de categoría, botones de actividad, cálculo previo del CO₂, historial por día | Registrar, editar y eliminar |
| Retos | Tarjetas con progreso y estado, tarjetas de retos disponibles | Unirse y seguir el progreso |
| Catálogo | Selector, formulario y lista con interruptores | Gestionar factores y retos |

Identidad visual inspirada en el páramo (niebla, frailejón, musgo y guayacán), tipografías Bricolage Grotesque y Atkinson Hyperlegible incluidas en el proyecto. Diseño responsive: navegación en la barra superior en computador y barra de pestañas inferior en celular.

## 10. Fases de implementación

### Fase 1 — Preparación
- **Objetivo:** repositorio, ramas y base de datos listos.
- **Actividades:** crear el repositorio con Git Flow, la estructura de carpetas y los `.env.example`; crear el proyecto en Neon y ejecutar `schema.sql`.
- **Entregable:** repositorio con `main` y `develop`, tablas creadas en Neon.

### Fase 2 — Núcleo funcional
- **Objetivo:** reglas de negocio y API completas.
- **Actividades:** dominio con pruebas, casos de uso, repositorios, autenticación y endpoints.
- **Entregable:** API documentada en `/docs` con las pruebas en verde.

### Fase 3 — Interfaz e integración
- **Objetivo:** frontend conectado a la API.
- **Actividades:** vistas de login, dashboard, actividades, retos y administración; despliegue en Render.
- **Entregable:** app funcionando en una URL pública.

### Fase 4 — Validación y entrega
- **Objetivo:** comprobar criterios de aceptación y publicar la versión.
- **Actividades:** pruebas funcionales, corrección de defectos, README y `release/1.0.0`.
- **Entregable:** etiqueta `v1.0.0` en `main` y demostración.

## 11. Estrategia de pruebas

- **Unitarias (`test_carbon.py`):** cálculo de CO₂, variación mensual, evaluación de retos, recomendaciones y progreso.
- **De API (`test_api.py`):** todos los endpoints con repositorios en memoria, sin base de datos: autenticación, validaciones, permisos y reglas de negocio.
- **De integración (`test_integration_db.py`):** flujo completo contra PostgreSQL real cuando existe `TEST_DATABASE_URL` (una rama de pruebas de Neon).
- **Funcionales:** recorrido manual en el navegador de cada criterio de aceptación.

| Requisito | Tipo de prueba | Evidencia esperada |
|---|---|---|
| RF-01, RF-02 | API | CP-01, CP-02, CP-03 en verde |
| RF-05, RF-07 | Unitaria, API e integración | CP-05 a CP-08 en verde |
| RF-08, RN-03 | API | CP-09 en verde |
| RF-09, RF-10 | API | CP-10 en verde |
| RF-11 | Unitaria, API e integración | CP-11 y CP-12 en verde |
| RF-12 | API | CP-13 en verde |
| RNF-02 | API | CP-14 en verde |

## 12. Seguridad y errores

- **Riesgos:** robo de contraseñas, acceso a datos de otros usuarios, inyección SQL y filtración de secretos.
- **Medidas:** bcrypt, JWT con vencimiento, filtro por `user_id` en todas las consultas de actividades, consultas con parámetros, secretos en variables de entorno y CORS restringido.
- **Manejo de excepciones:** cada error de negocio tiene su clase en `application/errors.py` y su respuesta en `api/error_handlers.py`. Los errores inesperados devuelven 500 con mensaje general y se registran en el log.

## 13. Riesgos técnicos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| El backend gratuito de Render se apaga tras 15 minutos sin uso | Medio | El frontend reintenta y muestra "Conectando con el servidor…"; abrir la app antes de la presentación |
| Factores de emisión poco precisos | Medio | Se documentan como valores de referencia y el administrador los puede ajustar |
| Exponer la cadena de conexión de Neon | Alto | `.env` en `.gitignore`, solo `.env.example` en el repositorio |
| Conflictos al integrar ramas | Medio | Pull requests pequeños y actualizar la rama con `develop` antes de abrirlos |
| Token robado en el navegador | Medio | Vencimiento de 60 minutos y cierre de sesión |

## 14. Control de versiones

- **Repositorio:** [URL del repositorio en GitHub]
- **Rama principal:** `main` (producción) y `develop` (integración).
- **Estrategia:** colaborativa con Git Flow.
- **Convenciones:**
  - Ramas: `feature/database-seed`, `feature/backend-api`, `feature/frontend`, `release/1.0.0`, `hotfix/<nombre>`.
  - Commits en inglés con `type: description` (`feat`, `fix`, `docs`, `test`, `chore`).
  - Todo entra por pull request con revisión de otro integrante; `release/*` se une a `main` con etiqueta y de vuelta a `develop`.

## 15. Criterios para iniciar la implementación

- [x] La constitución está aprobada.
- [x] Los requisitos están claros.
- [x] Se resolvieron las ambigüedades importantes.
- [x] La arquitectura está definida.
- [x] Las tecnologías están seleccionadas.
- [x] Los módulos tienen responsabilidades claras.
- [x] Se definieron las pruebas necesarias.
- [ ] El plan fue revisado y aprobado por el equipo.

## 16. Decisiones técnicas

| Decisión | Justificación | Fecha |
|---|---|---|
| psycopg con SQL directo en lugar de un ORM | Menos dependencias y control total de las consultas de agregación | 2026-11-30 |
| El CO₂ se guarda en la actividad | Si un factor cambia, las actividades anteriores conservan su valor histórico | 2026-11-30 |
| El estado del reto se evalúa al consultarlo | No requiere tareas programadas en el plan gratuito de Render | 2026-11-30 |
| JWT sin estado en `localStorage` | Sencillo de implementar y desplegar; se mitiga con vencimiento corto | 2026-11-30 |
| Pruebas de API con repositorios en memoria | Se ejecutan rápido y sin base de datos en cualquier computador | 2026-11-30 |
| Frontend organizado por pantallas (`routes`, `ui`, `lib`) | Cada pantalla tiene sus componentes juntos y lo reutilizable queda separado | 2026-11-30 |
| Fuentes incluidas con npm (Fontsource) | La app se ve igual sin depender de Google Fonts ni de internet | 2026-11-30 |

## 17. Resultado esperado

El backend queda organizado en capas, con las reglas de negocio aisladas y probadas, una API documentada en `/docs` y acceso a Neon solo desde los repositorios. El frontend queda organizado por pantallas, con una identidad visual propia, la sesión centralizada y manejo de carga y errores en todas las vistas. La aplicación se despliega en Render desde `main` con `render.yaml`, y el historial de Git muestra el trabajo por ramas de Git Flow hasta la versión `v1.0.0`.
