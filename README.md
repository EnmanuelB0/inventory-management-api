# Inventory Management API

API REST para administrar el inventario de una pequeña empresa. Es un proyecto de portafolio enfocado en habilidades Junior Backend: autenticación, roles, reglas de negocio, base de datos relacional y documentación de una API.

## Funcionalidades

- Registro e inicio de sesión con JWT.
- Roles de **Administrador** y **Empleado**.
- CRUD de categorías, proveedores y productos.
- Registro de entradas y salidas de inventario.
- Actualización automática de stock y prevención de salidas sin existencias suficientes.
- Consulta de productos con stock bajo.
- Búsqueda por nombre, filtro por categoría y paginación de productos.
- Documentación interactiva con Swagger.

## Tecnologías

- Python 3
- FastAPI
- SQLAlchemy ORM
- SQLite
- Pydantic
- Alembic
- JWT con `python-jose`
- Passlib con bcrypt

## Estructura

```text
app/
├── main.py
├── config.py
├── database.py
├── models/
├── schemas/
├── routers/
├── services/
└── utils/
alembic/
```

## Instalación y ejecución

1. Crea y activa un entorno virtual:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Instala las dependencias:

   ```powershell
   pip install -r requirements.txt
   ```

3. Crea el archivo de variables de entorno:

   ```powershell
   Copy-Item .env.example .env
   ```

4. Cambia al menos `SECRET_KEY` y `INITIAL_ADMIN_PASSWORD` dentro de `.env`.

5. Aplica la migración inicial:

   ```powershell
   alembic upgrade head
   ```

6. Inicia la API:

   ```powershell
   uvicorn app.main:app --reload
   ```

Abre Swagger en [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

En el primer inicio, la aplicación crea el administrador definido en `.env` si ese correo aún no existe.

## Autenticación y roles

- `POST /auth/register` crea usuarios con el rol **Empleado**.
- `POST /auth/login` recibe los campos del estándar OAuth2. En Swagger usa el correo en el campo `username` y la contraseña en `password`.
- Copia el `access_token` recibido y pulsa **Authorize** en Swagger para usar los endpoints protegidos.
- Un Administrador puede listar usuarios y cambiar su rol en `PATCH /users/{user_id}/role`.

| Acción | Administrador | Empleado |
| --- | :---: | :---: |
| Consultar productos, categorías, proveedores y movimientos | Sí | Sí |
| Registrar entradas y salidas | Sí | Sí |
| Crear, editar o eliminar productos, categorías y proveedores | Sí | No |
| Listar usuarios y cambiar roles | Sí | No |

## Endpoints principales

| Recurso | Endpoints |
| --- | --- |
| Autenticación | `POST /auth/register`, `POST /auth/login`, `GET /auth/me` |
| Usuarios | `GET /users`, `PATCH /users/{user_id}/role` |
| Categorías | `GET/POST /categories`, `GET/PATCH/DELETE /categories/{id}` |
| Proveedores | `GET/POST /suppliers`, `GET/PATCH/DELETE /suppliers/{id}` |
| Productos | `GET/POST /products`, `GET/PATCH/DELETE /products/{id}` |
| Inventario | `GET /inventory/movements`, `POST /inventory/entries`, `POST /inventory/exits` |

Ejemplo de búsqueda y paginación:

```text
GET /products?search=teclado&category_id=1&page=1&limit=10
```

Productos con stock bajo:

```text
GET /products/low-stock
```

## Reglas de negocio

- El stock solo cambia al registrar una entrada o una salida.
- Una salida no puede ser mayor que el stock disponible.
- No se puede eliminar una categoría o proveedor que tenga productos asociados.
- No se puede eliminar un producto que tenga movimientos de inventario, para conservar el historial.
- El SKU del producto, el correo del usuario y los nombres de categorías y proveedores son únicos.

## Migraciones

Después de modificar un modelo, crea y aplica una migración:

```powershell
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```

## Próximas mejoras

- Pruebas automatizadas.
- Despliegue en un servicio cloud.
- Exportación de reportes de inventario.
