# PROJECT_SPEC.md — EcoHuella

> **Etapa SDD:** 2. Especificación  
> **Propósito:** definir qué construir, para quién, con qué requisitos y cómo comprobarlo.

| Campo | Valor |
|---|---|
| Proyecto | EcoHuella |
| Versión | 1.0 |
| Responsables | [Integrante 1], [Integrante 2], [Integrante 3] |
| Fecha | 2026-11-30 |
| Estado | En revisión |

## 1. Descripción general

EcoHuella es una aplicación web que permite a una persona registrar sus actividades cotidianas que generan emisiones (cómo se transporta, cuánta energía consume, qué come y cuántos residuos produce). A partir de factores de emisión guardados en la base de datos, calcula cuántos kilogramos de CO₂ equivalente (kg CO₂e) produce cada actividad, le muestra su huella acumulada con indicadores y gráficas, le da recomendaciones según la categoría que más contamina y le propone retos ecológicos para reducirla.

Resuelve el problema de que la mayoría de las personas no sabe cuánto contamina con sus hábitos diarios ni cuál de ellos pesa más. Está dirigida a estudiantes, familias y cualquier persona interesada en reducir su impacto ambiental.

## 2. Objetivos

### Objetivo general

Desarrollar EcoHuella, una aplicación web que permita a los usuarios registrar sus actividades diarias, calcular su huella de carbono y visualizar su evolución para fomentar hábitos más sostenibles.

### Objetivos específicos

1. Construir una API REST en FastAPI conectada a PostgreSQL en Neon que gestione usuarios, actividades, factores de emisión y retos.
2. Calcular automáticamente las emisiones de cada actividad con factores de emisión almacenados en la base de datos.
3. Diseñar una interfaz en React con TypeScript que muestre la huella total, por categoría y por mes, con recomendaciones.
4. Ofrecer retos ecológicos a los que el usuario se pueda unir y ver su progreso.
5. Desplegar la aplicación en Render aplicando Git Flow y pruebas automatizadas.

## 3. Usuarios y necesidades

- **Usuarios:** usuario registrado, que registra sus actividades y consulta su huella, y administrador, que gestiona los factores de emisión y los retos.
- **Problema:** las personas no tienen una forma sencilla de medir cuánto CO₂ generan sus hábitos ni de saber en qué área pueden mejorar.
- **Beneficio esperado:** conocer la huella de carbono en cifras concretas, identificar la categoría que más contamina y tener metas medibles para reducirla.

## 4. Alcance

### Incluye

- Registro e inicio de sesión con JWT.
- Consulta de categorías y factores de emisión.
- Registro, edición, eliminación e historial de actividades con cálculo automático de CO₂.
- Dashboard con huella del mes, variación frente al mes anterior, totales por categoría, totales de los últimos 6 meses y recomendaciones.
- Retos ecológicos: listar, unirse y ver progreso y estado.
- Panel de administración para crear, editar y desactivar factores de emisión y retos.
- Script de datos de demostración y despliegue en Render con base de datos en Neon.

### No incluye

- Aplicación móvil nativa (la web es responsive).
- Inicio de sesión con redes sociales y recuperación de contraseña por correo.
- Integración con medidores, dispositivos IoT o APIs de terceros.
- Ranking público o red social entre usuarios.
- Compra o venta de bonos de carbono y cualquier tipo de pago.

## 5. Requisitos funcionales

### RF-01 — Registrar usuario
- **Descripción:** crear una cuenta nueva con rol `user`.
- **Entrada:** nombre, correo y contraseña.
- **Resultado:** 201 con los datos del usuario sin la contraseña. Si el correo ya existe, 400.

### RF-02 — Iniciar sesión
- **Descripción:** validar las credenciales y entregar un token JWT.
- **Entrada:** correo y contraseña.
- **Resultado:** token válido por 60 minutos y datos del usuario. Credenciales inválidas, 401.

### RF-03 — Consultar perfil
- **Descripción:** obtener los datos del usuario autenticado.
- **Entrada:** token JWT.
- **Resultado:** nombre, correo, rol y fecha de registro.

### RF-04 — Consultar categorías y factores
- **Descripción:** listar las categorías (Transporte, Energía, Alimentación, Residuos) y los factores de emisión activos.
- **Entrada:** filtro opcional por categoría.
- **Resultado:** factores con nombre, unidad (km, kWh, m³, kg, porción) y kg de CO₂ por unidad.

### RF-05 — Registrar actividad
- **Descripción:** guardar una actividad y calcular su CO₂.
- **Entrada:** factor, cantidad, fecha y nota opcional.
- **Resultado:** actividad guardada con `co2_kg = cantidad × kg_co2_per_unit`, calculado por el backend.

### RF-06 — Listar actividades
- **Descripción:** historial del usuario autenticado.
- **Entrada:** filtros opcionales por categoría y rango de fechas, página y tamaño de página.
- **Resultado:** actividades de la más reciente a la más antigua, con el total de registros.

### RF-07 — Editar actividad
- **Descripción:** modificar una actividad propia.
- **Entrada:** id de la actividad y sus datos.
- **Resultado:** actividad actualizada con el CO₂ recalculado.

### RF-08 — Eliminar actividad
- **Descripción:** borrar una actividad propia.
- **Entrada:** id de la actividad.
- **Resultado:** 204. Si no existe o es de otro usuario, 404.

### RF-09 — Resumen de la huella
- **Descripción:** calcular los indicadores del dashboard.
- **Entrada:** rango de fechas opcional (por defecto, el mes actual).
- **Resultado:** total de kg CO₂e, número de actividades, total por categoría, total de los últimos 6 meses, variación porcentual frente al mes anterior y categoría con más emisiones.

### RF-10 — Recomendaciones
- **Descripción:** sugerir acciones según la categoría con más emisiones.
- **Entrada:** resumen del usuario.
- **Resultado:** tres recomendaciones de esa categoría, o una recomendación general si no hay actividades.

### RF-11 — Retos ecológicos
- **Descripción:** listar retos activos, unirse a uno y consultar el progreso.
- **Entrada:** id del reto.
- **Resultado:** inscripción con fecha de inicio (hoy) y fin (inicio + duración − 1). El progreso compara las emisiones del usuario en la categoría del reto durante el periodo con la meta máxima. Estados: `in_progress` (en curso), `completed` (cumplido) y `failed` (no cumplido).

### RF-12 — Administrar factores y retos
- **Descripción:** el administrador crea, edita, activa y desactiva factores de emisión y retos.
- **Entrada:** datos del factor o del reto.
- **Resultado:** cambios guardados. Un usuario sin rol `admin` recibe 403.

### RF-13 — Cargar datos de demostración
- **Descripción:** preparar la base con el catálogo, una cuenta de administrador y una cuenta demo con unos 4 meses de actividades.
- **Entrada:** variables `SEED_*` del archivo `.env`.
- **Resultado:** base lista para la presentación.

## 6. Requisitos no funcionales

- **RNF-01 Rendimiento:** las consultas responden en menos de 1 segundo con hasta 1.000 actividades por usuario, sin contar el arranque en frío de Render o Neon. Las listas se paginan (10 en la interfaz, máximo 100 por petición).
- **RNF-02 Seguridad:** contraseñas con bcrypt, autenticación con JWT, secretos en variables de entorno, conexión SSL con Neon, CORS limitado al frontend y consultas SQL con parámetros.
- **RNF-03 Usabilidad:** interfaz en español, mensajes de error por campo, confirmación antes de eliminar, vista previa del CO₂ antes de guardar y registro de una actividad en menos de 30 segundos.
- **RNF-04 Mantenibilidad:** Clean Architecture en el backend, frontend organizado por pantallas (`routes`, `ui`, `lib`), pruebas con pytest y Git Flow.
- **RNF-05 Compatibilidad:** funciona en las dos últimas versiones de Chrome, Firefox y Edge, en computador y celular. Backend con Python 3.11 o superior y frontend con Node.js 22 o superior.

## 7. Tecnologías

| Tecnología | Uso | Obligatoria |
|---|---|---|
| Python | Backend y reglas de cálculo | Sí |
| FastAPI + Uvicorn | API REST | Sí |
| Pydantic | Validación | Sí |
| psycopg | Conexión con PostgreSQL | Sí |
| PyJWT + bcrypt | Sesiones y contraseñas | Sí |
| PostgreSQL (Neon) | Base de datos | Sí |
| React + TypeScript + Vite | Interfaz web | Sí |
| React Router, Axios | Navegación y consumo de la API | Sí |
| Recharts | Gráficas | Sí |
| pytest | Pruebas | Sí |
| Git + GitHub (Git Flow) | Control de versiones | Sí |
| Render | Despliegue | Sí |

## 8. Arquitectura propuesta

- **Tipo:** cliente-servidor de tres capas: frontend (React) → API REST (FastAPI) → base de datos (PostgreSQL en Neon). Dentro del backend, Clean Architecture con capas de dominio, aplicación, infraestructura y API.
- **Justificación:** separar frontend y backend permite desarrollarlos y probarlos por aparte. Clean Architecture deja las reglas de CO₂ y de retos aisladas y fáciles de probar sin base de datos.
- **Componentes:**
  - **Frontend:** vistas, formularios, gráficas y manejo de la sesión.
  - **API:** autenticación, validación y coordinación de los casos de uso.
  - **Dominio:** cálculo de CO₂, variación mensual, evaluación de retos y recomendaciones.
  - **Infraestructura:** repositorios con psycopg, cifrado y tokens.
  - **Base de datos:** usuarios, catálogo, actividades y retos.

## 9. Estructura inicial de carpetas

```text
EcoHuella/
├── docs/                    CONSTITUTION.md, PROJECT_SPEC.md, PLAN.md, TASKS.md
├── database/schema.sql      Tablas y catálogo inicial
├── backend/
│   ├── app/
│   │   ├── domain/          Entidades y reglas (carbon.py)
│   │   ├── application/     Casos de uso, interfaces y errores
│   │   ├── infrastructure/  psycopg, seguridad y configuración
│   │   └── api/             Rutas, esquemas y manejo de errores
│   ├── scripts/seed_data.py Datos de demostración
│   └── tests/               Pruebas con pytest
├── frontend/src/
│   ├── app/                 Rutas y protección de rutas
│   ├── routes/              auth, home, activities, challenges, admin (una carpeta por pantalla)
│   ├── ui/                  Componentes reutilizables: barra superior, campos, anillo de progreso
│   ├── lib/                 API, sesión, formatos y colores de categoría
│   └── hooks/               useFetch (carga con reintentos)
├── render.yaml
└── README.md
```

## 10. Módulos

### Módulo 1 — Autenticación
- **Responsabilidad:** registro, inicio de sesión, token JWT y roles.
- **Funciones:** registrar, iniciar sesión, obtener usuario actual, exigir rol de administrador.

### Módulo 2 — Catálogo
- **Responsabilidad:** categorías y factores de emisión.
- **Funciones:** listar categorías y factores, crear, editar y desactivar factores.

### Módulo 3 — Actividades
- **Responsabilidad:** registro de actividades y cálculo de CO₂.
- **Funciones:** crear, listar con filtros y paginación, editar y eliminar.

### Módulo 4 — Estadísticas
- **Responsabilidad:** resumen de la huella y recomendaciones.
- **Funciones:** totales por periodo, categoría y mes, variación mensual y recomendaciones.

### Módulo 5 — Retos
- **Responsabilidad:** retos e inscripciones.
- **Funciones:** listar, unirse, calcular progreso y estado, crear y editar retos.

### Módulo 6 — Datos de demostración
- **Responsabilidad:** preparar la base para pruebas y presentación.
- **Funciones:** ejecutar el esquema, crear administrador y usuario demo con actividades.

## 11. Entidades y datos principales

**users**

| Atributo | Tipo | Descripción |
|---|---|---|
| id | SERIAL | Identificador |
| name | VARCHAR(100) | Nombre |
| email | VARCHAR(150), único | Correo de acceso, en minúsculas |
| password_hash | VARCHAR(255) | Contraseña cifrada con bcrypt |
| role | VARCHAR(10) | `user` o `admin` |
| created_at | TIMESTAMP | Fecha de registro |

**categories**

| Atributo | Tipo | Descripción |
|---|---|---|
| id | SERIAL | Identificador |
| name | VARCHAR(50), único | Transporte, Energía, Alimentación, Residuos |
| description | VARCHAR(255) | Descripción |
| icon | VARCHAR(30) | Ícono para el frontend |

**emission_factors**

| Atributo | Tipo | Descripción |
|---|---|---|
| id | SERIAL | Identificador |
| category_id | INTEGER (FK) | Categoría |
| name | VARCHAR(100) | Ej.: Carro a gasolina |
| unit | VARCHAR(20) | km, kWh, m³, kg, porción |
| kg_co2_per_unit | NUMERIC(10,4) | Factor de conversión |
| source | VARCHAR(200) | Origen del valor |
| active | BOOLEAN | Si se puede usar en nuevas actividades |

**activities**

| Atributo | Tipo | Descripción |
|---|---|---|
| id | SERIAL | Identificador |
| user_id | INTEGER (FK) | Dueño |
| factor_id | INTEGER (FK) | Tipo de actividad |
| quantity | NUMERIC(12,2) | Cantidad mayor que 0 |
| co2_kg | NUMERIC(14,4) | Emisión calculada por el backend |
| date | DATE | Día de la actividad, no futura |
| note | VARCHAR(255) | Opcional |
| created_at | TIMESTAMP | Fecha de registro |

**challenges**

| Atributo | Tipo | Descripción |
|---|---|---|
| id | SERIAL | Identificador |
| title | VARCHAR(100), único | Ej.: Semana de movilidad limpia |
| description | VARCHAR(255) | Explicación |
| category_id | INTEGER (FK) | Categoría evaluada |
| max_co2_kg | NUMERIC(10,2) | Máximo de emisiones permitido |
| duration_days | SMALLINT | Entre 1 y 90 días |
| active | BOOLEAN | Visible para los usuarios |

**user_challenges**

| Atributo | Tipo | Descripción |
|---|---|---|
| id | SERIAL | Identificador |
| user_id | INTEGER (FK) | Participante |
| challenge_id | INTEGER (FK) | Reto |
| start_date | DATE | Inicio |
| end_date | DATE | Fin |
| status | VARCHAR(15) | `in_progress`, `completed`, `failed` |

**Factores iniciales** (valores de referencia con fines académicos, ajustables desde el panel de administración):

| Categoría | Factor | Unidad | kg CO₂e por unidad |
|---|---|---|---|
| Transporte | Carro a gasolina | km | 0,192 |
| Transporte | Moto | km | 0,103 |
| Transporte | Bus o transporte público | km | 0,105 |
| Transporte | Bicicleta o a pie | km | 0 |
| Energía | Electricidad (red Colombia) | kWh | 0,126 |
| Energía | Gas natural | m³ | 1,98 |
| Alimentación | Carne de res | kg | 27 |
| Alimentación | Pollo | kg | 6,9 |
| Alimentación | Comida vegetariana | porción | 0,5 |
| Residuos | Basura no reciclada | kg | 0,58 |
| Residuos | Residuos reciclados | kg | 0,02 |

**Retos iniciales:** Semana de movilidad limpia (Transporte, 0 kg, 7 días), Ahorro de energía (Energía, 45 kg, 30 días), Mes con menos carne (Alimentación, 45 kg, 30 días) y Reciclador del mes (Residuos, 8 kg, 30 días).

## 12. Gestión de estado

- **Backend:** sin estado. La información vive en Neon y la identidad viaja en el token JWT.
- **Frontend:** `SessionProvider` (`lib/session.tsx`) guarda la sesión (token y usuario en `localStorage`) y Axios agrega el token a cada petición. Si la API responde 401 se cierra la sesión y se vuelve a la pantalla de entrada. Cada pantalla carga sus datos con el hook `useFetch` (datos, carga, reintentos si el servidor está despertando y error) y los vuelve a pedir después de guardar.

## 13. Interfaz de usuario

| Vista | Contenido |
|---|---|
| Entrar y crear cuenta | Mensaje del producto a la izquierda y formulario con validación por campo a la derecha |
| Mi huella (inicio) | Frase principal con los kg del mes, comparación con el mes anterior, barra de presupuesto de carbono dividida por categoría con una marca de referencia de 2 t al año (≈167 kg al mes), gráfica de área de los últimos 6 meses, ranking de categorías e ideas para reducir |
| Registro diario | Tarjetas de categoría, botones con los tipos de actividad, cantidad con su unidad, fecha y nota, cálculo del CO₂ antes de guardar, e historial agrupado por día con filtro, paginación, editar y eliminar |
| Retos | Mis retos con anillo de progreso, estado y días restantes, y lista de retos para unirse |
| Catálogo (solo administrador) | Selector entre factores y retos, formulario para crear o editar y lista con interruptor para activar o desactivar |

La referencia de 2 t de CO₂ al año por persona se muestra solo como guía visual; no cambia ningún cálculo ni regla de negocio.

## 14. Navegación y flujo

1. Abrir la app → registrarse o iniciar sesión.
2. Ver el dashboard con la huella del mes.
3. Ir a Actividades y registrar una (por ejemplo, 20 km en carro a gasolina).
4. El backend calcula 3,84 kg de CO₂e y lo guarda en Neon.
5. El dashboard y los retos se actualizan con la nueva actividad.
6. Unirse a un reto y seguir su progreso.

## 15. Persistencia de datos

- **Qué se guarda:** usuarios, categorías, factores de emisión, actividades, retos e inscripciones.
- **Dónde:** PostgreSQL en Neon (la rama principal para producción y otra rama para pruebas).
- **Cuánto tiempo:** mientras exista la cuenta. El token JWT no se guarda en la base de datos y vence a los 60 minutos.

## 16. Reglas de negocio

- **RN-01:** el CO₂ de una actividad siempre lo calcula el backend: `co2_kg = quantity × kg_co2_per_unit`, redondeado a 4 decimales. El valor enviado por el cliente se ignora.
- **RN-02:** la cantidad debe ser mayor que 0 y menor que 100.000, y la fecha no puede ser futura (hora de Colombia).
- **RN-03:** un usuario solo puede ver, editar y eliminar sus propias actividades e inscripciones.
- **RN-04:** solo se pueden registrar actividades con factores activos. Los factores no se borran, se desactivan, y desactivarlos no cambia las actividades ya guardadas.
- **RN-05:** un usuario no puede tener el mismo reto en curso dos veces.
- **RN-06:** un reto pasa a `failed` apenas las emisiones del usuario en su categoría superan la meta, y a `completed` cuando termina el periodo sin superarla. Un reto cerrado no cambia de estado.
- **RN-07:** solo los usuarios con rol `admin` gestionan factores y retos.
- **RN-08:** al editar una actividad se recalcula su CO₂. Si se cambia el factor, el nuevo debe estar activo.

## 17. Restricciones negativas

El sistema **NO** debe:

- Devolver la contraseña ni su hash en ninguna respuesta.
- Aceptar el CO₂ enviado por el cliente.
- Mostrar datos de un usuario a otro.
- Exponer la cadena de conexión de Neon ni el `JWT_SECRET`.
- Borrar factores de emisión con actividades asociadas.
- Incluir funcionalidades fuera del alcance de la sección 4.

## 18. Manejo de errores

| Situación | Respuesta |
|---|---|
| Correo ya registrado | 400, "El correo ya está registrado" |
| Credenciales inválidas | 401, "Correo o contraseña incorrectos" |
| Token ausente, inválido o vencido | 401 y el frontend vuelve al login |
| Usuario sin permisos de administrador | 403, "No tienes permisos para esta acción" |
| Actividad o reto inexistente o de otro usuario | 404, "Recurso no encontrado" |
| Datos inválidos (cantidad ≤ 0, fecha futura, campos vacíos) | 422 con el mensaje de cada campo, que el formulario muestra junto al campo |
| Factor inactivo | 400, "El factor seleccionado no está disponible" |
| Reto ya en curso | 400, "Ya tienes este reto en curso" |
| Base de datos no disponible | 503, el frontend reintenta y muestra "Conectando con el servidor…" |
| Error inesperado | 500 con mensaje general, el detalle queda solo en el log |

## 19. Criterios de aceptación

- **CA-01:** un usuario nuevo puede registrarse, iniciar sesión y ver su dashboard con 0 kg.
- **CA-02:** al registrar "Carro a gasolina, 20 km" se guarda con 3,84 kg de CO₂e.
- **CA-03:** al editar la cantidad a 10 km el CO₂ cambia a 1,92 kg y el dashboard lo refleja.
- **CA-04:** un usuario no puede ver ni modificar las actividades de otro (la API responde 404).
- **CA-05:** la suma de los totales por categoría es igual al total del dashboard.
- **CA-06:** al unirse a "Semana de movilidad limpia" (meta 0 kg) y registrar 10 km en carro, el reto queda "No cumplido".
- **CA-07:** un usuario sin rol de administrador que intenta crear un factor recibe 403.
- **CA-08:** `/docs` muestra todos los endpoints.
- **CA-09:** el repositorio tiene `main`, `develop`, ramas `feature/*` integradas por pull request y la etiqueta `v1.0.0` en `main`.

## 20. Casos de prueba

| ID | Requisito | Escenario | Resultado esperado |
|---|---|---|---|
| CP-01 | RF-01 | Registro con datos válidos | 201 y sin `password_hash` |
| CP-02 | RF-01 | Registro con correo existente | 400 |
| CP-03 | RF-02 | Login con contraseña incorrecta | 401 |
| CP-04 | RF-04 | Factores de la categoría Transporte | Solo factores activos de Transporte |
| CP-05 | RF-05 | Actividad de 20 km en carro | `co2_kg = 3.84` |
| CP-06 | RF-05 | Cantidad -5 o 0 | 422 con error en `quantity` |
| CP-07 | RF-05 | Fecha de mañana | 422 con error en `date` |
| CP-08 | RF-07 | Editar de 20 a 10 km | `co2_kg = 1.92` |
| CP-09 | RF-08 | Usuario B elimina actividad de A | 404 |
| CP-10 | RF-09 | Actividades en dos categorías | Totales correctos y suma igual al total |
| CP-11 | RF-11 | Unirse dos veces al mismo reto en curso | 400 |
| CP-12 | RF-11 | Emisiones por encima de la meta | Estado `failed` |
| CP-13 | RF-12 | Usuario normal crea un factor | 403 |
| CP-14 | RNF-02 | Petición sin token a `/activities` | 401 |

Todos están automatizados en `backend/tests/` (los IDs aparecen en los nombres de las pruebas).

## 21. Instrucciones para la IA

El agente de IA debe:

1. Leer `CONSTITUTION.md`.
2. Leer completamente `PROJECT_SPEC.md`.
3. Respetar las tecnologías aprobadas.
4. Seguir la arquitectura definida.
5. No agregar funcionalidades no especificadas.
6. Consultar cuando existan ambigüedades.
7. Implementar una tarea a la vez.
8. Relacionar los cambios con los requisitos.
9. Ejecutar las pruebas disponibles.
10. Informar limitaciones y errores.

## 22. Orden recomendado de implementación

1. Preparación: repositorio, Git Flow, estructura y proyecto en Neon.
2. Base de datos: `schema.sql` y datos de demostración.
3. Dominio: cálculo de CO₂, retos y recomendaciones con sus pruebas.
4. API: autenticación, catálogo, actividades, estadísticas, retos y administración.
5. Interfaz: login, dashboard, actividades, retos y administración.
6. Integración y despliegue en Render.
7. Pruebas finales y documentación.

El orden definitivo está en `PLAN.md` y `TASKS.md`.

## 23. Resultado esperado

Al terminar, cualquier persona puede entrar a EcoHuella desde el navegador, crear su cuenta, registrar sus actividades y ver al instante cuántos kg de CO₂e ha generado, en qué categoría contamina más y cómo evoluciona mes a mes. Puede unirse a retos y saber si los está cumpliendo. El administrador mantiene actualizados los factores y los retos. Todo se guarda en PostgreSQL en Neon, la API está documentada en `/docs`, la app está publicada en Render y el código está versionado con Git Flow con la versión `v1.0.0` en `main`.

## 24. Definición de terminado

- [ ] Requisitos obligatorios implementados.
- [ ] Restricciones respetadas.
- [ ] Criterios de aceptación verificados.
- [ ] Pruebas ejecutadas.
- [ ] Errores conocidos documentados.
- [ ] Aplicación desplegada y funcionando.
- [ ] Código organizado.
- [ ] Documentación actualizada.

## 25. Registro de cambios

| Versión | Fecha | Cambio | Responsable |
|---|---|---|---|
| 1.0 | 2026-11-30 | Creación inicial | [Nombre] |
