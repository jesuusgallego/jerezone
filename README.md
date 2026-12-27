# JereZone

Agenda de eventos de Jerez de la Frontera, pensada para el móvil y sin instalar nada. La idea es juntar en un solo sitio los eventos del Ayuntamiento y los de organizadores privados (peñas, tabancos, bodegas, grupos…).

Proyecto del **Trabajo Fin de Grado** de Ingeniería Informática (Escuela Superior de Ingeniería, Universidad de Cádiz).

- **Web publicada:** <https://jerezone.netlify.app>
- **Prototipo de diseño:** [móvil](https://jesuusgallego.github.io/jerezone/) · [escritorio](https://jesuusgallego.github.io/jerezone/escritorio.html)

---

## Índice

1. [Estado actual](#estado-actual)
2. [Tecnologías y por qué se usan](#tecnologías-y-por-qué-se-usan)
3. [Estructura del repositorio](#estructura-del-repositorio)
4. [Modelo de datos](#modelo-de-datos)
5. [Importador de eventos del Ayuntamiento](#importador-de-eventos-del-ayuntamiento)
6. [Cuentas y sesión](#cuentas-y-sesión)
7. [Puesta en marcha](#puesta-en-marcha)
8. [Variables de entorno](#variables-de-entorno)
9. [Endpoints](#endpoints)
10. [Seguridad](#seguridad)
11. [Despliegue](#despliegue)
12. [Limitaciones y pendiente](#limitaciones-y-pendiente)

---

## Estado actual

| Parte | Estado |
|---|---|
| Importación de eventos del Ayuntamiento | Hecha, probada con un JSON de ejemplo |
| Agenda pública (móvil y escritorio) | Hecha |
| Detalle de evento (móvil y escritorio) | Hecho |
| Cuentas: registro, login y sesión | Hecho en la API, **faltan las pantallas** |
| Zona del organizador (publicar eventos) | Pendiente |
| Administración, IA y notificaciones | Pendiente |

### Qué se puede hacer en la web

- Ver los eventos en **filas por categoría**, con flechas para pasarlas en escritorio.
- Filtrar por día: **Hoy, Mañana, Finde o 7 días**, con una línea que dice qué fechas se están viendo.
- Filtrar por **categoría** (en escritorio, en un lateral con el número de eventos). Solo salen las categorías que tienen algún evento.
- Distinguir los eventos **Oficiales** (del Ayuntamiento) y los que están **En curso**.
- Entrar en el **detalle** de un evento: próximas fechas, lugar, precio, descripción, cartel a pantalla completa, enlace a jerez.es y aviso si está cancelado o ya ha terminado.

---

## Tecnologías y por qué se usan

### Backend (`backend/`)

| Tecnología | Para qué se usa | Por qué |
|---|---|---|
| **Python 3.11+** | Lenguaje del backend | Lo conozco bien y viene bien para la futura parte de IA. Hace falta 3.11 por `StrEnum` y `datetime.UTC`. |
| **FastAPI + Uvicorn** | API REST y servidor que la ejecuta | Valida los datos con los tipos de Python y genera sola la documentación (`/docs`). |
| **SQLAlchemy 2 + psycopg 3** | Acceso a la base de datos | Las tablas se manejan como clases, sin escribir SQL a mano. |
| **Alembic** | Migraciones | Los cambios del esquema quedan versionados en Git y la BD se crea igual en cualquier sitio. |
| **Pydantic + pydantic-settings** | Validar datos y leer el `.env` | Si algo no tiene el formato esperado, falla antes de llegar a la BD. |
| **nh3** | Limpiar el HTML de las descripciones | Vienen de una fuente externa y así se evitan ataques XSS. |
| **httpx** | Descargar el JSON del Ayuntamiento | Cliente HTTP sencillo, con tiempo máximo de espera. |
| **pwdlib (Argon2)** | Guardar las contraseñas | Argon2 es un algoritmo pensado para contraseñas y pwdlib trae unos ajustes seguros. |
| **PyJWT** | Token de sesión | La sesión va en el propio token y no hace falta guardarla en la BD. |

### Base de datos

| Tecnología | Para qué se usa | Por qué |
|---|---|---|
| **PostgreSQL 16** | Base de datos | Los datos están muy relacionados, es gratuita y maneja bien las fechas con zona horaria. |
| **Docker Compose** | Levantar PostgreSQL en local | No hay que instalarlo en el ordenador. |

### Frontend (`frontend/`)

| Tecnología | Para qué se usa | Por qué |
|---|---|---|
| **React 19** | Interfaz | Permite dividir la web en componentes reutilizables. |
| **React Router** | Cambiar de pantalla | Cada evento tiene su propia URL sin recargar la web. |
| **lucide-react** | Iconos | Iconos en componentes, con el mismo estilo todos. |
| **Vite** | Desarrollo y compilación | Arranca rápido y recarga al guardar. |
| **ESLint** | Revisar el código | Avisa de errores antes de ejecutar. |

El CSS está separado por componentes y páginas, un archivo para cada uno, para encontrar los estilos fácilmente.

---

## Estructura del repositorio

```
jerezone/
├── backend/
│   ├── alembic/versions/       # Migraciones: esquema inicial, categorías y tipo de organizador
│   ├── app/
│   │   ├── main.py             # Punto de entrada de la API
│   │   ├── config.py           # Lee el .env
│   │   ├── database.py         # Conexión a la BD
│   │   ├── seguridad.py        # Contraseñas, tokens y clave de importación
│   │   ├── esquemas.py         # Datos que devuelve la API de eventos
│   │   ├── esquemas_usuarios.py# Datos de registro y login
│   │   ├── models/             # Tablas: Evento, Sesion, Lugar, Categoria, Usuario
│   │   ├── rutas/              # auth.py, eventos.py, importar.py
│   │   └── importacion/        # descargar, lector, transformar, guardar
│   ├── alembic.ini
│   └── requirements.txt
├── frontend/
│   ├── public/                 # Logo, iconos y _redirects
│   └── src/
│       ├── pages/              # Agenda y DetalleEvento
│       ├── components/         # Tarjeta, fila, filtros, días y línea de fechas
│       ├── api.js              # Llamadas a la API
│       ├── dias.js             # Cálculo de los rangos de días
│       └── formato.js          # Formato de fechas y precios
├── resources/eventos.json      # JSON de ejemplo del Ayuntamiento
├── docker-compose.yml          # PostgreSQL en un contenedor
└── netlify.toml                # Configuración de Netlify
```

---

## Modelo de datos

Idea clave: un **evento** es la actividad (una obra de teatro) y una **sesión** es cada fecha y hora en la que se hace. Una obra con 5 funciones es 1 evento con 5 sesiones.

```mermaid
erDiagram
    CATEGORIAS ||--o{ EVENTOS : "clasifica"
    LUGARES    ||--o{ EVENTOS : "acoge"
    USUARIOS   |o--o{ EVENTOS : "organiza (opcional)"
    EVENTOS    ||--o{ SESIONES : "tiene"
```

| Tabla | Qué guarda |
|---|---|
| `eventos` | Título, subtítulo, descripción, imagen, precio, origen, categoría, lugar y organizador. |
| `sesiones` | Fecha de inicio y fin, si está cancelada y su id en el Ayuntamiento. |
| `lugares` | Nombre, dirección y coordenadas. |
| `categorias` | Flamenco, Zambombas, Música, Teatro, Infantil, Vino y gastronomía, Caballos, Exposiciones, Deportes y Otros. |
| `usuarios` | Correo, hash de la contraseña, nombre, rol y tipo de organizador. |

Decisiones de diseño:

- **`Decimal` para el precio**, para no tener errores de redondeo con el dinero.
- **Fechas con zona horaria.** La web las muestra en hora de Madrid.
- **Roles y origen como texto con `CHECK`**, porque es más fácil de cambiar que un `ENUM` de Postgres.
- **Nombres fijos para las restricciones**, para que Alembic pueda modificarlas.

---

## Importador de eventos del Ayuntamiento

Funciona en cuatro pasos separados:

1. **Descargar** (`descargar.py`): baja el JSON de `URL_AYUNTAMIENTO`.
2. **Leer** (`lector.py`): lo valida con Pydantic.
3. **Transformar** (`transformar.py`): traduce las categorías por prioridad, elige la imagen, calcula la hora de fin, limpia el HTML y agrupa las fechas de un mismo evento (título + lugar + descripción).
4. **Guardar** (`guardar.py`): crea o actualiza eventos, lugares y sesiones.

Cosas importantes:

- **Importar dos veces no duplica nada**: cada sesión se reconoce por su id del Ayuntamiento.
- **Las sesiones futuras que desaparecen del JSON se cancelan**, no se borran.
- **Un JSON vacío no se importa**, para no cancelarlo todo por un fallo.

---

## Cuentas y sesión

Ver la agenda **no necesita cuenta**. Las cuentas son de tipo `usuario` u `organizador` (este último indica además el tipo de local o grupo). El rol `admin` existe en la base de datos, pero no se puede elegir al registrarse.

1. **Registro:** se guarda solo el hash de la contraseña. El correo no se puede repetir.
2. **Login:** devuelve un **token JWT** que dura 7 días.
3. **Peticiones privadas:** se manda el token en la cabecera `Authorization: Bearer <token>`.

Para probarlo sin la web: en `/docs`, haz el login, copia el token y pégalo en el botón **Authorize**.

---

## Puesta en marcha

### Requisitos

- Git
- Docker Desktop
- Python 3.11 o superior
- Node.js 22.13 o superior

### 1. Clonar el repositorio

```bash
git clone https://github.com/jesuusgallego/jerezone.git
cd jerezone
```

### 2. Crear el `.env` en la raíz

El `.env` está en el `.gitignore`, así que no se sube.

```env
# Datos con los que Docker crea la base de datos
POSTGRES_USER=jerezone
POSTGRES_PASSWORD=tu_contrasena
POSTGRES_DB=jerezone

# Conexión del backend (tiene que coincidir con lo de arriba)
DATABASE_URL=postgresql+psycopg://jerezone:tu_contrasena@localhost:5432/jerezone

# Webs que pueden llamar a la API (separadas por comas)
CORS_ORIGINS=http://localhost:5173

# Clave para lanzar la importación (obligatoria)
TOKEN_IMPORTACION=pon_una_clave_larga

# Clave con la que se firman los tokens de sesión (obligatoria)
CLAVE_JWT=pon_otra_clave_larga

# API de eventos del Ayuntamiento (opcional)
URL_AYUNTAMIENTO=
```

Para generar una clave segura:

```bash
# Imprime 64 caracteres aleatorios
python -c "import secrets; print(secrets.token_hex(32))"
```

### 3. Base de datos

```bash
# Arranca PostgreSQL en segundo plano
docker compose up -d
```

### 4. Backend

```bash
cd backend

# Crear y activar un entorno virtual (también vale conda)
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS

# Instalar las dependencias
pip install -r requirements.txt

# Crear las tablas y cargar las categorías
alembic upgrade head

# Arrancar la API con recarga automática
uvicorn app.main:app --reload
```

La API queda en <http://127.0.0.1:8000> y su documentación en <http://127.0.0.1:8000/docs>.

### 5. Cargar eventos de ejemplo

Desde `backend`, con el entorno activado:

```bash
# Guarda en la BD los eventos del JSON de ejemplo (se puede repetir)
python -m app.importacion.guardar ../resources/eventos.json
```

### 6. Frontend

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
```

Los eventos de ejemplo son de 2025, así que para verlos hay que indicar una fecha en la URL:
<http://localhost:5173/?desde=2025-04-25>

Otros comandos:

```bash
npm run lint       # revisar el código
npm run build      # versión de producción (carpeta dist/)
npm run preview    # probar la versión de producción
```

---

## Variables de entorno

| Variable | Dónde se usa | Obligatoria | Descripción |
|---|---|---|---|
| `POSTGRES_USER` | Docker | En local | Usuario de PostgreSQL. |
| `POSTGRES_PASSWORD` | Docker | En local | Contraseña de PostgreSQL. |
| `POSTGRES_DB` | Docker | En local | Nombre de la base de datos. |
| `DATABASE_URL` | Backend y Alembic | Sí | Conexión a la BD. |
| `TOKEN_IMPORTACION` | Backend | Sí | Clave para lanzar la importación. |
| `CLAVE_JWT` | Backend | Sí | Clave para firmar los tokens de sesión. |
| `CORS_ORIGINS` | Backend | No | Por defecto `http://localhost:5173`. |
| `URL_AYUNTAMIENTO` | Backend | No | Necesaria solo para importar desde la API. |
| `VITE_API_URL` | Frontend | No | Dirección de la API. Por defecto `http://127.0.0.1:8000`. |

---

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/health` | Comprueba que la API responde. |
| `GET` | `/health/db` | Comprueba también la base de datos. |
| `GET` | `/eventos` | Eventos sin terminar ni cancelar, ordenados por fecha. Admite `?desde=AAAA-MM-DD`. |
| `GET` | `/eventos/{id}` | Detalle de un evento. `404` si no existe. |
| `POST` | `/importar/ayuntamiento` | Importa los eventos. Pide la cabecera `X-Token-Importacion`. |
| `POST` | `/auth/registro` | Crea una cuenta. `409` si el correo ya existe. |
| `POST` | `/auth/login` | Devuelve el token y los datos de la cuenta. |
| `GET` | `/auth/yo` | Datos de la cuenta del token. `401` si no vale. |

---

## Seguridad

- **Secretos fuera del código**, en el `.env`.
- **Contraseñas** guardadas como hash Argon2, nunca en claro.
- **Login** con el mismo mensaje de error falle el correo o la contraseña, para no dar pistas.
- **Token JWT** firmado y con caducidad. No va cifrado, por eso solo lleva el id y la fecha de caducidad.
- **Importación protegida** con una clave que se compara con `secrets.compare_digest`, que tarda siempre lo mismo.
- **HTML saneado** con una lista blanca de etiquetas y enlaces.
- **CORS** limitado a las webs configuradas.

---

## Despliegue

| Parte | Servicio |
|---|---|
| Frontend | Netlify (despliegue automático desde GitHub) |
| API | Render |
| Base de datos | Neon |

- En **Netlify** hay que definir `VITE_API_URL`. El `netlify.toml` se salta el build si no cambia nada en `frontend/`.
- En **Render** hay que definir `DATABASE_URL`, `CORS_ORIGINS`, `TOKEN_IMPORTACION` y `CLAVE_JWT`.
- Las **migraciones** se tienen que aplicar también en la base de datos de Neon.
- En el plan gratuito de Render, la primera petición tarda porque el servidor está dormido.

---

## Limitaciones y pendiente

**Limitaciones conocidas**

- La importación solo está probada con el JSON de ejemplo, falta la URL real del Ayuntamiento.
- El importador nunca asigna las categorías Flamenco, Zambombas ni Caballos.
- No hay tests automáticos, las pruebas son manuales.
- No habrá moderación previa de los eventos de organizadores.

**Pendiente**

- Pantallas de registro y login.
- Zona del organizador y rol de administrador.
- Creación de eventos con IA y notificaciones.
- PWA y protección de datos (RGPD).

---

## Autor

**Jesús Gallego**, Trabajo Fin de Grado, Universidad de Cádiz.