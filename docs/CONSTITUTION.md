# CONSTITUTION.md — EcoHuella

> **Etapa SDD:** 1. Constitución  
> **Propósito:** definir reglas y restricciones para el equipo y los agentes de IA.

| Campo | Valor |
|---|---|
| Proyecto | EcoHuella |
| Versión | 1.0 |
| Responsables | [Integrante 1], [Integrante 2], [Integrante 3] |
| Fecha | 2026-11-30 |
| Estado | En revisión |

## 1. Propósito

Esta constitución establece los principios, tecnologías, convenciones y restricciones del proyecto **EcoHuella**, una aplicación web para que cualquier persona registre sus actividades diarias (transporte, energía, alimentación y residuos), conozca cuántos kilogramos de CO₂ equivalente genera y se comprometa con retos ecológicos para reducir su huella de carbono.

Las reglas aplican tanto al equipo de desarrollo como a las herramientas de inteligencia artificial que se usen durante el proyecto.

## 2. Tecnologías obligatorias

**Lenguaje**
| Tecnología | Uso | Justificación |
|---|---|---|
| Python | Backend, reglas de cálculo de CO₂ y scripts de datos | Lenguaje sencillo, con muy buen soporte para APIs y bases de datos |
| TypeScript | Frontend con React | Detecta errores de tipos antes de ejecutar y hace el código más fácil de mantener |
| SQL | Tablas en Neon, consultas de actividades, totales y retos | Estándar de las bases de datos relacionales, gratuito y rápido |

**Biblioteca/framework**
| Tecnología | Uso | Justificación |
|---|---|---|
| FastAPI | API REST de EcoHuella | Documentación automática en `/docs`, validación integrada y fácil despliegue |
| Uvicorn | Servidor para ejecutar la API | Servidor recomendado para FastAPI |
| Pydantic | Validación de datos de entrada y salida | Viene integrado con FastAPI |
| psycopg | Conexión de Python con PostgreSQL | Conector oficial y moderno de PostgreSQL, consultas con parámetros |
| PyJWT | Tokens de sesión (JWT) | Estándar para autenticar APIs sin guardar sesiones en el servidor |
| bcrypt | Cifrado de contraseñas | Algoritmo de hash seguro y lento a propósito, evita guardar contraseñas en texto plano |
| React | Interfaz web | Componentes reutilizables y el framework más usado |
| React Router | Navegación entre vistas | Organiza la app por páginas sin recargar |
| Axios | Enlace entre frontend y API | Simplifica las peticiones HTTP y permite agregar el token en todas |
| Recharts | Gráficas del dashboard | Poco código y resultado profesional |

**Herramienta**
| Tecnología | Uso | Justificación |
|---|---|---|
| PostgreSQL (Neon) | Base de datos en la nube | Gratuita, sin instalar servidor y con ramas para pruebas |
| Vite | Crear, correr y compilar el React | Arranca rápido y recarga en tiempo real |
| pytest | Pruebas automatizadas del backend | Sencillo y estándar en Python |
| Git + GitHub | Control de versiones con Git Flow | Historial, ramas, pull requests y conexión con Render |
| Render | Despliegue del backend y del frontend | Plan gratuito y URL pública |

## 3. Principios de desarrollo

- **Organización modular:** el backend se divide en dominio (entidades y reglas de CO₂), aplicación (casos de uso), infraestructura (base de datos y seguridad) y API (rutas y esquemas). El frontend se divide en `routes` (una carpeta por pantalla: entrar, inicio, registro diario, retos y catálogo), `ui` (componentes reutilizables) y `lib` (API, sesión, formatos y categorías).
- **Separación de responsabilidades:** el frontend muestra información y envía datos, la API valida y coordina, el dominio calcula el CO₂ y evalúa los retos, y la infraestructura solo guarda y consulta.
- **Una sola fuente de verdad:** los factores de emisión viven en la base de datos, no en el código. El CO₂ siempre lo calcula el backend.
- **Manejo de errores:** los datos inválidos se rechazan con mensajes claros en español por campo. Los errores del servidor devuelven un mensaje general sin detalles internos. El frontend nunca se queda en blanco: muestra carga, reconexión o error con botón para reintentar.
- **Pruebas y documentación:** cada regla de negocio tiene prueba con pytest, la API queda documentada en `/docs` y el README explica cómo ejecutar y desplegar el proyecto.

## 4. Convenciones de programación

- **Archivos:** Python en `snake_case.py`, componentes de React en `PascalCase.tsx`, hooks en `useCamelCase.ts`, servicios y utilidades en `camelCase.ts`, tablas SQL en `snake_case` y en plural (`activities`, `emission_factors`).
- **Variables y funciones:** `snake_case` en Python, `camelCase` en TypeScript y `UPPER_SNAKE_CASE` para constantes. Los nombres del código van en inglés y los textos que ve el usuario en español.
- **Clases y módulos:** clases, interfaces, tipos y componentes en `PascalCase`, un componente por archivo.
- **Comentarios:** en español, solo cuando expliquen el *por qué*. Docstrings en casos de uso y reglas del dominio, indicando el requisito (RF/RN) que cumplen. Sin código comentado.
- **Estructura:**
  - Backend con Clean Architecture: el dominio y los casos de uso no dependen de FastAPI, psycopg, bcrypt ni PyJWT.
  - Frontend por pantallas: cada pantalla vive en `routes/<pantalla>` con sus componentes propios; lo reutilizable va en `ui` y `lib`. Una pantalla no importa archivos de otra.
  - La lógica de negocio nunca va en las rutas de la API ni en los componentes de React.

## 5. Restricciones no negociables

El proyecto **NO** debe:

- Guardar contraseñas en texto plano ni devolver el hash de la contraseña en ninguna respuesta.
- Guardar la cadena de conexión de Neon, el `JWT_SECRET` o cualquier clave en el código, ni subir el archivo `.env` a GitHub.
- Aceptar el valor de CO₂ enviado por el cliente: siempre lo calcula el backend.
- Permitir que un usuario vea, edite o elimine información de otro usuario.
- Borrar factores de emisión que ya tienen actividades: solo se desactivan.
- Usar tecnologías que no estén en la sección 2 sin acuerdo de todo el equipo.
- Subir cambios directamente a `main` o `develop`: todo entra por pull request siguiendo Git Flow.
- Depender de servicios de pago: todo debe funcionar con los planes gratuitos de Neon y Render.

## 6. Seguridad y privacidad

- **Datos tratados:** nombre, correo, contraseña cifrada, rol y las actividades que el usuario registra (tipo, cantidad, fecha, nota y CO₂ calculado).
- **Datos que no se deben guardar:** contraseñas en texto plano, ubicación exacta, documentos de identidad, datos de pago ni información sensible en las notas.
- **Validaciones obligatorias:** el backend valida todo con Pydantic: formato de correo, contraseña de 8 a 72 caracteres, cantidad mayor que 0, fecha no futura, factor existente y activo, y que el recurso pertenezca al usuario. El frontend también valida, pero la validación del backend es la que manda.
- **Autenticación:** toda ruta, excepto `/health`, `/auth/register` y `/auth/login`, exige un token JWT válido que vence a los 60 minutos. Las rutas de administración exigen el rol `admin`.
- **Servicios externos permitidos:** solo Neon y Render, con conexión cifrada (SSL). La API solo acepta peticiones del dominio del frontend (CORS).
- **Manejo de secretos:** las claves van en variables de entorno (en local en `backend/.env`). El repositorio solo incluye `.env.example` sin valores reales. Si una clave se filtra, se cambia de inmediato.

## 7. Reglas para el uso de IA

1. Leer `CONSTITUTION.md` y `PROJECT_SPEC.md` antes de implementar.
2. Respetar las tecnologías y restricciones aprobadas.
3. No agregar funcionalidades por iniciativa propia.
4. Solicitar aclaraciones ante contradicciones o decisiones importantes sin resolver.
5. Trabajar en una tarea verificable de `TASKS.md` a la vez.
6. Explicar los archivos creados o modificados.
7. No declarar pruebas exitosas sin evidencia de ejecución.
8. Informar riesgos, limitaciones y decisiones técnicas.

## 8. Control de versiones

- **Repositorio:** [URL del repositorio en GitHub]
- **Estrategia:** Git Flow.

| Rama | Uso |
|---|---|
| `main` | Versión estable que se despliega en Render. Cada entrega lleva una etiqueta (`v1.0.0`). |
| `develop` | Rama de integración del trabajo terminado. |
| `feature/*` | Una rama por funcionalidad, creada desde `develop`: `feature/database-seed`, `feature/backend-api` y `feature/frontend`. Se borran al integrarse. |
| `release/*` | Preparación de una versión (`release/1.0.0`): README, despliegue y ajustes finales. Se une a `main` y a `develop`. |
| `hotfix/*` | Correcciones urgentes sobre `main`. Se unen a `main` y a `develop`. |

- **Commits:** en inglés, cortos, con el formato `type: description`, por ejemplo `feat: add activity form`, `fix: validate future dates`, `docs: update README`, `test: add challenge rules tests`.
- **Revisiones:** todo cambio entra por pull request con al menos una aprobación de otro integrante. No se integra una rama si sus pruebas fallan.

## 9. Gestión de cambios

1. Registrar la modificación propuesta (issue en GitHub).
2. Justificarla.
3. Evaluar su impacto en especificación, plan y pruebas.
4. Obtener aprobación del equipo.
5. Actualizar los archivos afectados.

| Fecha | Regla modificada | Justificación | Aprobó |
|---|---|---|---|
| [Fecha] | [Regla] | [Motivo] | [Nombre] |

## 10. Checklist de aprobación

- [x] Tecnologías definidas.
- [x] Principios y convenciones documentados.
- [x] Restricciones explícitas.
- [x] Seguridad y privacidad consideradas.
- [x] Reglas para la IA aprobadas.
- [ ] Constitución revisada por el equipo.

**Estado final:** En revisión
