# EcoHuella

Aplicación web para medir y reducir tu huella de carbono. Registras tus actividades diarias (transporte, energía, alimentación y residuos), EcoHuella calcula cuántos **kg de CO₂ equivalente** generas, te muestra tu evolución mes a mes, te da recomendaciones según la categoría que más contamina y te propone **retos ecológicos**.

> Los factores de emisión son valores de referencia con fines académicos. El administrador los puede ajustar desde la app.

Proyecto desarrollado con Spec-Driven Development. La especificación completa está en [docs/](docs/):
[CONSTITUTION.md](docs/CONSTITUTION.md), [PROJECT_SPEC.md](docs/PROJECT_SPEC.md), [PLAN.md](docs/PLAN.md) y [TASKS.md](docs/TASKS.md).

## Tecnologías

| Parte | Tecnologías |
|---|---|
| Backend | Python 3.13, FastAPI, Uvicorn, Pydantic, psycopg |
| Seguridad | JWT (PyJWT) y contraseñas cifradas con bcrypt |
| Frontend | React 19, TypeScript, Vite, React Router, Axios, Recharts, fuentes Bricolage Grotesque y Atkinson Hyperlegible |
| Base de datos | PostgreSQL en Neon |
| Pruebas | pytest |
| Despliegue | Render (Web Service y Static Site) |

## Estructura

```text
EcoHuella/
├── docs/                 Documentos SDD
├── database/schema.sql   Tablas y catálogo inicial (categorías, factores y retos)
├── backend/
│   ├── app/
│   │   ├── domain/          Entidades y reglas: cálculo de CO₂, retos y recomendaciones
│   │   ├── application/     Casos de uso, interfaces y errores de negocio
│   │   ├── infrastructure/  psycopg, bcrypt, JWT y configuración
│   │   └── api/             Rutas de FastAPI y esquemas de Pydantic
│   ├── scripts/seed_data.py Datos de demostración
│   └── tests/               Pruebas con pytest
├── frontend/src/
│   ├── app/                 Rutas y protección de rutas
│   ├── routes/              Una carpeta por pantalla: auth, home, activities, challenges, admin
│   ├── ui/                  Componentes reutilizables
│   ├── lib/                 API, sesión, formatos y colores de categoría
│   └── hooks/               useFetch
└── render.yaml           Configuración de despliegue en Render
```

## Cómo se calcula la huella

Cada actividad usa un **factor de emisión** guardado en la base de datos:

```
kg CO₂e = cantidad × factor
```

Ejemplo: 20 km en carro a gasolina × 0,192 kg/km = **3,84 kg de CO₂e**. El cálculo siempre lo hace el backend, el valor que envíe el cliente se ignora.

| Categoría | Factores incluidos |
|---|---|
| Transporte | Carro a gasolina, moto, bus, bicicleta o a pie |
| Energía | Electricidad (red Colombia), gas natural |
| Alimentación | Carne de res, pollo, comida vegetariana |
| Residuos | Basura no reciclada, residuos reciclados |

**Retos:** cada reto tiene una categoría, una meta máxima de kg de CO₂ y una duración. Queda *no cumplido* apenas se supera la meta y *cumplido* si termina el periodo sin superarla.

## Ejecutar en local

### Requisitos

- Python 3.11 o superior
- Node.js 22 o superior
- Una base de datos en [Neon](https://neon.tech) (plan gratuito)

### 1. Base de datos

En el panel de Neon abre el **SQL Editor**, pega el contenido de `database/schema.sql` y ejecútalo. Copia la cadena de conexión desde el botón **Connect**.

### 2. Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Copia `backend/.env.example` como `backend/.env` y completa:

- `DATABASE_URL`: la cadena de conexión de Neon (debe terminar en `?sslmode=require`).
- `JWT_SECRET`: una clave larga. Genera una con `python -c "import secrets; print(secrets.token_hex(32))"`.
- `SEED_*`: correos y contraseñas de las cuentas de demostración.

```bash
python -m scripts.seed_data     # crea las tablas si faltan, el administrador y el usuario demo con ~4 meses de actividades
uvicorn app.main:app --reload   # API en http://localhost:8000
```

La documentación de la API queda en http://localhost:8000/docs.

> El script `seed_data` borra y vuelve a crear el usuario demo, sirve para reiniciar la demostración. No toca a los demás usuarios.

### 3. Frontend

```bash
cd frontend
npm install
```

Copia `frontend/.env.example` como `frontend/.env` y ejecuta:

```bash
npm run dev   # http://localhost:5173
```

### 4. Pruebas

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest
```

Para incluir la prueba de integración contra PostgreSQL real, define `TEST_DATABASE_URL` con una base de pruebas (por ejemplo, una rama de Neon), nunca con la de producción.

## Despliegue en Render

El archivo `render.yaml` define los dos servicios. En Render: **New** → **Blueprint** → elige el repositorio.

Variables que hay que llenar en el panel:

| Servicio | Variable | Valor |
|---|---|---|
| ecohuella-api | `DATABASE_URL` | Cadena de conexión de Neon |
| ecohuella-api | `CORS_ORIGINS` | URL del frontend, ej. `https://ecohuella-web.onrender.com` |
| ecohuella-api | `JWT_SECRET` | Render la genera sola |
| ecohuella-web | `VITE_API_URL` | URL del backend, ej. `https://ecohuella-api.onrender.com` |

Si `VITE_API_URL` cambia, hay que volver a desplegar el frontend, porque Vite la incluye al compilar.

## Endpoints

Todas las rutas, menos `/health`, `/auth/register` y `/auth/login`, requieren el encabezado `Authorization: Bearer <token>`.

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/health` | Estado de la API |
| POST | `/auth/register` | Crear cuenta (RF-01) |
| POST | `/auth/login` | Iniciar sesión y obtener el token (RF-02) |
| GET | `/auth/me` | Perfil del usuario (RF-03) |
| GET | `/categories` | Categorías (RF-04) |
| GET | `/factors?category_id=` | Factores de emisión activos (RF-04) |
| GET | `/activities?category_id=&date_from=&date_to=&page=&page_size=` | Historial paginado (RF-06) |
| POST | `/activities` | Registrar actividad y calcular su CO₂ (RF-05) |
| PUT | `/activities/{id}` | Editar actividad (RF-07) |
| DELETE | `/activities/{id}` | Eliminar actividad (RF-08) |
| GET | `/stats/summary?date_from=&date_to=` | Huella, totales y recomendaciones (RF-09, RF-10) |
| GET | `/challenges` | Retos activos (RF-11) |
| GET | `/challenges/mine` | Mis retos con progreso (RF-11) |
| POST | `/challenges/{id}/join` | Unirse a un reto (RF-11) |
| GET, POST, PUT | `/admin/factors`, `/admin/factors/{id}` | Gestionar factores, solo administrador (RF-12) |
| GET, POST, PUT | `/admin/challenges`, `/admin/challenges/{id}` | Gestionar retos, solo administrador (RF-12) |

## Git Flow

| Rama | Uso |
|---|---|
| `main` | Versión estable que se despliega, con etiquetas (`v1.0.0`) |
| `develop` | Integración del trabajo terminado |
| `feature/database-seed` | Esquema de la base y datos de demostración |
| `feature/backend-api` | Dominio, casos de uso, API y pruebas |
| `feature/frontend` | Interfaz en React |
| `release/1.0.0` | README, despliegue y ajustes finales de la versión |

```bash
git checkout develop
git checkout -b feature/nombre    # trabajar y hacer commits
git push -u origin feature/nombre # abrir pull request hacia develop
```

## Para la presentación

- Abre la app 1 o 2 minutos antes: el backend gratuito de Render se apaga tras 15 minutos sin uso y tarda hasta un minuto en arrancar. Mientras tanto la app muestra "Conectando con el servidor…".
- Inicia sesión con la cuenta demo para mostrar *Mi huella* con datos, y con la de administrador para mostrar el *Catálogo*.
- Para demostrar un reto no cumplido: únete a "Semana de movilidad limpia" y registra unos kilómetros en carro.

## Limitaciones conocidas

- Los factores de emisión son valores de referencia y no reemplazan una medición oficial.
- La variación mensual compara el mes en curso (incompleto) con el mes anterior completo.
- El estado de los retos se actualiza cuando el usuario los consulta, no con una tarea programada.
- No hay recuperación de contraseña por correo.

## Equipo

- [Integrante 1]: backend y pruebas, aprobación de pull requests
- [Integrante 2]: base de datos, datos de demostración y despliegue
- [Integrante 3]: frontend
