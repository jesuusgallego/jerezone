# JereZone

Agenda de eventos de Jerez de la Frontera. La aplicación reúne en un solo sitio los eventos que publica el Ayuntamiento (que se importan de su JSON) y, más adelante, los que publiquen los organizadores.

Proyecto del **Trabajo Fin de Grado** de Ingeniería Informática (Escuela Superior de Ingeniería, Universidad de Cádiz).

---

## Índice

1. [Tecnologías y por qué se usan](#tecnologías-y-por-qué-se-usan)
2. [Estructura del repositorio](#estructura-del-repositorio)
3. [Modelo de datos](#modelo-de-datos)
4. [Importador de eventos del Ayuntamiento](#importador-de-eventos-del-ayuntamiento)
5. [Puesta en marcha](#puesta-en-marcha)
6. [Variables de entorno](#variables-de-entorno)
7. [Endpoints actuales](#endpoints-actuales)
8. [Seguridad](#seguridad)
9. [Despliegue](#despliegue)

---

## Tecnologías y por qué se usan

### Backend (`backend/`)

| Tecnología | Para qué se usa | Por qué esta y no otra |
|---|---|---|
| **Python 3.11+** | Lenguaje del backend | Es el lenguaje que mejor conozco para datos y APIs, y tiene librerías muy buenas para validar y limpiar datos. Se pide 3.11 o superior porque se usa `StrEnum`. |
| **FastAPI** | Framework de la API REST | Es rápido, usa tipos de Python y genera solo la documentación interactiva (`/docs`). Tiene muy poco código repetido comparado con otros frameworks. |
| **Uvicorn** | Servidor que ejecuta FastAPI | Es el servidor ASGI recomendado para FastAPI. Con `--reload` se reinicia al guardar cambios. |
| **SQLAlchemy 2** | ORM (tablas como clases de Python) | Permite trabajar con la base de datos sin escribir SQL a mano. |
| **psycopg 3** | Driver de PostgreSQL | Es el driver moderno y oficial de PostgreSQL para Python. |
| **Alembic** | Migraciones de la base de datos | Guarda la historia de los cambios del esquema como código versionado en Git, así cualquiera puede crear la BD igual con un solo comando. |
| **Pydantic + pydantic-settings** | Validar datos y leer el `.env` | Valida que el JSON del Ayuntamiento tiene los campos y tipos esperados (si cambia el formato, falla al leerlo y no al guardar datos corruptos). También lee la configuración con comprobación de tipos. |
| **nh3** | Limpiar el HTML de las descripciones | Las descripciones vienen en HTML de una fuente externa. nh3 deja solo las etiquetas permitidas y evita ataques XSS. |

### Base de datos

| Tecnología | Para qué se usa | Por qué |
|---|---|---|
| **PostgreSQL 16** | Base de datos principal | Es una base de datos relacional robusta y gratuita. Los eventos, sesiones, lugares y usuarios tienen relaciones claras, y Postgres maneja bien las fechas con zona horaria. |
| **Docker Compose** | Levantar PostgreSQL en un contenedor | No hace falta instalar Postgres en el ordenador y todos usamos la misma versión. Los datos se guardan en un volumen (`pgdata`), así que no se pierden al apagar el contenedor. |

### Frontend (`frontend/`)

| Tecnología | Para qué se usa | Por qué |
|---|---|---|
| **React 19** | Interfaz de usuario | Permite dividir la web en componentes reutilizables y es una de las librerías con más documentación y comunidad. |
| **Vite** | Servidor de desarrollo y empaquetado | Arranca casi al instante y recarga la página al guardar (HMR). Es la herramienta recomendada hoy para proyectos nuevos de React. |
| **ESLint** | Revisión del código JavaScript | Detecta errores y malas prácticas antes de ejecutar (incluye reglas para hooks de React). |

### Despliegue

| Tecnología | Para qué se usa | Por qué |
|---|---|---|
| **Netlify** | Publicar el frontend | Despliega automáticamente al hacer `push` a GitHub. El `netlify.toml` evita reconstruir la web cuando solo cambia el backend, para no gastar créditos. |
| **GitHub** | Control de versiones | Historial de cambios del proyecto (commits pequeños y con mensaje descriptivo). |

---

## Estructura del repositorio

```
jerezone/
├── backend/
│   ├── alembic/              # Migraciones de la BD
│   │   └── versions/         #   1ª: esquema inicial · 2ª: carga de categorías
│   ├── app/
│   │   ├── main.py           # Punto de entrada de la API (FastAPI)
│   │   ├── config.py         # Lee la configuración del .env (pydantic-settings)
│   │   ├── database.py       # Conexión a la BD, sesiones y clase Base
│   │   ├── models/           # Tablas: Evento, Sesion, Lugar, Categoria, Usuario
│   │   └── importacion/      # Importador del JSON del Ayuntamiento
│   │       ├── esquemas.py   #   Cómo viene el JSON (pydantic)
│   │       ├── lector.py     #   1) Leer y validar
│   │       ├── transformar.py#   2) Limpiar y adaptar
│   │       └── guardar.py    #   3) Guardar en la BD sin duplicar
│   ├── alembic.ini
│   └── requirements.txt      # Dependencias de Python
├── frontend/                 # React + Vite
│   ├── public/_redirects     # Regla de Netlify para que funcione la SPA
│   └── src/
├── docker-compose.yml        # PostgreSQL en un contenedor
├── netlify.toml              # Configuración de Netlify
└── .env                      # Variables secretas (NO se sube a Git)
```

---

## Modelo de datos

Idea clave: un **evento** es la actividad (por ejemplo, una obra de teatro) y una **sesión** es cada fecha y hora concretas en las que se hace. Una obra con 5 funciones es 1 evento con 5 sesiones, no 5 eventos repetidos.

```mermaid
erDiagram
    CATEGORIAS ||--o{ EVENTOS : "clasifica"
    LUGARES    ||--o{ EVENTOS : "acoge"
    USUARIOS   |o--o{ EVENTOS : "organiza (opcional)"
    EVENTOS    ||--o{ SESIONES : "tiene"
```

| Tabla | Qué guarda |
|---|---|
| `eventos` | Título, subtítulo, descripción (HTML limpio), imagen, precio, origen (`ayuntamiento` / `organizador`), categoría, lugar y organizador. |
| `sesiones` | Fecha de inicio y fin (con zona horaria), si está cancelada, y el id que tenía en el Ayuntamiento (`id_externo`, único). |
| `lugares` | Nombre, dirección y coordenadas (latitud y longitud) para poder ponerlos en un mapa. |
| `categorias` | Flamenco, Zambombas, Música, Teatro, Infantil, Vino y gastronomía, Caballos, Exposiciones, Deportes y Otros. |
| `usuarios` | Email (único), hash de la contraseña, nombre y rol (`usuario`, `organizador` o `admin`). |

Decisiones de diseño que merece la pena conocer:

- **`Decimal` para el precio** (`Numeric(8,2)`), no `float`, para evitar errores de redondeo con dinero.
- **Fechas con zona horaria** (`DateTime(timezone=True)`) en todas las tablas.
- **Enums guardados como texto + `CHECK`** (`native_enum=False`), no como tipo `ENUM` de Postgres, porque es más fácil de modificar en futuras migraciones.
- **Convención de nombres** para índices y restricciones (`pk_eventos`, `fk_...`), para que Alembic pueda modificarlas o borrarlas sin problemas.
- **Restricción `CHECK`** en las sesiones: la fecha de fin no puede ser anterior a la de inicio.
- **Contraseñas**: la tabla guarda el *hash*, nunca la contraseña en claro.

---

## Importador de eventos del Ayuntamiento

Lee el JSON de eventos del Ayuntamiento de Jerez y lo guarda en la base de datos. Funciona en tres pasos independientes:

1. **Leer** (`lector.py`): carga el fichero y lo valida con pydantic. Si falta un campo o un tipo no coincide, falla aquí, antes de tocar la BD.
2. **Transformar** (`transformar.py`): funciones puras (no tocan la BD) que:
   - traducen las categorías del Ayuntamiento a las nuestras, con una lista de **prioridad** (si un evento es "Teatro" e "Infantil", gana Teatro);
   - eligen la primera imagen válida (`.jpg`, `.jpeg` o `.png`);
   - calculan la fecha de fin (si `hasta == desde` no hay hora de fin; si es anterior, se entiende que acaba de madrugada y se suma un día);
   - **limpian el HTML** de las descripciones con una lista blanca;
   - **agrupan** los registros del JSON que son el mismo evento en distintas fechas, usando una clave (título + lugar + descripción) normalizada sin tildes, mayúsculas ni espacios de más.
3. **Guardar** (`guardar.py`): crea o actualiza eventos, lugares y sesiones.

Propiedades importantes:

- **Se puede ejecutar varias veces sin duplicar nada** (es *idempotente*): las sesiones se reconocen por su `id_externo` y los lugares por su nombre normalizado.
- **Cancela sesiones desaparecidas**: si una sesión futura ya no aparece en el JSON, se marca como `cancelado`. Si vuelve a aparecer, se "descancela".
- **Protección contra JSON vacío**: si el fichero no trae eventos, no se importa nada. Así un fallo de descarga no cancela por error todas las sesiones futuras.
- El `commit` lo hace quien llama a `guardar_eventos`, para poder deshacer todo si algo falla.

---

## Puesta en marcha

### Requisitos

- [Git](https://git-scm.com/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (para la base de datos)
- [Python 3.11 o superior](https://www.python.org/downloads/)
- [Node.js](https://nodejs.org/) (versión 26.13.0 o en adelante) y npm

### 1. Clonar el repositorio

```bash
git clone https://github.com/jesuusgallego/jerezone.git
cd jerezone
```

### 2. Crear el archivo `.env` (en la raíz del proyecto)

Copia este ejemplo y cambia los valores. El `.env` está en el `.gitignore`, así que no se sube al repositorio.

```env
# Datos que usa Docker para crear la base de datos
POSTGRES_USER=jerezone
POSTGRES_PASSWORD=tu_contrasena
POSTGRES_DB=jerezone

# URL de conexión que usa el backend (formato: driver://usuario:contraseña@host:puerto/base_de_datos)
DATABASE_URL=postgresql+psycopg://jerezone:tu_contrasena@localhost:5432/jerezone

# Webs que pueden llamar a la API desde el navegador (separadas por comas)
CORS_ORIGINS=http://localhost:5173

# Clave secreta para lanzar la importación. Es obligatoria
TOKEN_IMPORTACION=rellena_con_tu_token

# Dirección de la API de eventos del Ayuntamiento
URL_AYUNTAMIENTO=url_de_la_api_cuando_este_disponible
```

### 3. Levantar la base de datos

```bash
# Arranca PostgreSQL en segundo plano (-d)
docker compose up -d
```

### 4. Backend

```bash
cd backend

# Crear y activar el entorno virtual
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS

# Instalar las dependencias
pip install -r requirements.txt

# Crear las tablas y cargar las categorías (migraciones)
alembic upgrade head

# Arrancar la API (con recarga automática al guardar)
uvicorn app.main:app --reload
```

La API queda en <http://127.0.0.1:8000> y la documentación automática en <http://127.0.0.1:8000/docs>.

### 5. Importar eventos del Ayuntamiento

Con el entorno virtual activo y desde la carpeta `backend`:

```bash
# Solo leer y validar el JSON (no toca la BD)
python -m app.importacion.lector ruta/al/fichero.json

# Ver estadísticas de la transformación (categorías, sin imagen, agrupación...)
python -m app.importacion.transformar ruta/al/fichero.json

# Guardar los eventos en la BD (se puede repetir sin duplicar)
python -m app.importacion.guardar ruta/al/fichero.json
```

### 6. Frontend

```bash
cd frontend
npm install
npm run dev        # servidor de desarrollo en http://localhost:5173
```

Otros comandos útiles:

```bash
npm run lint       # revisar el código con ESLint
npm run build      # generar la versión de producción (carpeta dist/)
npm run preview    # probar la versión de producción en local
```

---

## Variables de entorno

| Variable | Dónde se usa | Descripción |
|---|---|---|
| `POSTGRES_USER` | Docker Compose | Usuario de PostgreSQL. |
| `POSTGRES_PASSWORD` | Docker Compose | Contraseña de PostgreSQL. |
| `POSTGRES_DB` | Docker Compose | Nombre de la base de datos. |
| `DATABASE_URL` | Backend y Alembic | URL de conexión a la BD. **Obligatoria**: si falta, la app no arranca. |
| `CORS_ORIGINS` | Backend | Webs con permiso para llamar a la API, separadas por comas. Por defecto `http://localhost:5173`. |
| `VITE_API_URL` | Frontend | Dirección de la API. Si no existe, usa `http://127.0.0.1:8000`. |
| `TOKEN_IMPORTACION` | Backend | Clave que hay que mandar para lanzar la importación. **Obligatoria**: si falta, la app no arranca. |
| `URL_AYUNTAMIENTO` | Backend | Dirección de la API de eventos del Ayuntamiento. Opcional. |

---

## Endpoints actuales

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/health` | Comprueba que la API está levantada. Devuelve `{"status": "ok"}`. |
| `GET` | `/health/db` | Igual, pero comprobando también la conexión con la base de datos. |
| `GET` | `/docs` | Documentación interactiva (Swagger UI), generada por FastAPI. |
| `GET` | `/eventos` | Agenda pública: eventos con sesiones futuras y no canceladas, ordenados por fecha. Admite `?desde=AAAA-MM-DD` opcional. |
| `POST` | `/importar/ayuntamiento` | Descarga el JSON del Ayuntamiento y lo guarda en la BD. Exige la cabecera `X-Token-Importacion`. |

---

## Seguridad

- **Secretos fuera del código**: contraseñas y URL de la BD están en el `.env`, que está en el `.gitignore`. Alembic también usa la URL del `.env` en vez de la del `alembic.ini`.
- **HTML sanitizado**: las descripciones del Ayuntamiento se limpian con una lista blanca de etiquetas y atributos. Solo se permiten enlaces `http`, `https`, `mailto` y `tel`, así que se bloquean cosas como `javascript:` o `onclick`. Es una defensa contra XSS.
- **CORS restringido** a las webs indicadas en `CORS_ORIGINS`.
- **Validación de entrada** con pydantic: se rechazan datos con campos que faltan o de tipo incorrecto.
- **Contraseñas** guardadas como hash, nunca en claro.
- **Ruta de importación protegida** con una clave en cabecera que se comara con `secrets.compare_digest`, siempre tarda lo mismo.

---

## Despliegue

- **Frontend**: Netlify, con despliegue automático desde GitHub.
  - `frontend/public/_redirects` redirige cualquier ruta a `index.html`, necesario para que una SPA no dé 404 al recargar.
  - `netlify.toml` define un `ignore` que se salta el build cuando el commit no modifica nada dentro de `frontend/`.
  - En Netlify hay que definir `VITE_API_URL` apuntando a la API desplegada.
- **Backend**: Render (API) y Neon (DB) (`requirements.txt` con versiones fijadas y CORS configurable por variable de entorno). Al desplegar hay que definir `DATABASE_URL`, `CORS_ORIGINS` y `TOKEN_IMPORTACION` con los valores de producción.

---

## Autor

**Jesús Gallego** — Trabajo Fin de Grado, Universidad de Cádiz.