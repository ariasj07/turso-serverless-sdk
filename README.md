# turso-serverless-sdk

Query builder básico en Python sobre `turso-serverless`.

## Requisitos

- Python 3
- `turso-serverless`

Instalación de la dependencia:

```bash
pip install turso-serverless
```

## Estructura

- `turso_sdk.py`: Implementación de la clase `QueryBuilder`.

## Uso

```python
import turso_serverless
from turso_sdk import QueryBuilder

db_conn = turso_serverless.connect(
    url="libsql://su-base-de-datos.turso.io",
    auth_token="su-token",
)

# Consultar todos los registros
usuarios = QueryBuilder(db_conn).table("users").select().execute()

# Consultar columnas específicas con filtro
activos = (
    QueryBuilder(db_conn)
    .table("users")
    .select("id, name")
    .where("active", 1)
    .execute()
)

# Insertar un registro (devuelve el registro insertado con RETURNING *)
nuevo = (
    QueryBuilder(db_conn)
    .table("users")
    .insert({"name": "Ana", "active": 1})
    .execute()
)
```

## API de `QueryBuilder`

- `QueryBuilder(conn)`: Inicializa el constructor de consultas con la conexión. Por defecto prepara una consulta `SELECT *`.
- `table(table: str)`: Define el nombre de la tabla destino. Es obligatorio llamarlo antes de `select`, `insert`, `where` o `execute` (lanza `ValueError` si falta o está vacío).
- `select(columns="*")`: Configura la consulta `SELECT` con las columnas indicadas.
- `insert(data: dict)`: Configura una sentencia `INSERT INTO <table> (...) VALUES (...) RETURNING *` a partir de un diccionario.
- `where(column: str, value)`: Agrega una condición `column = ?`. Múltiples llamadas se concatenan con `AND`.
- `execute()`: Ejecuta la consulta en la conexión, realiza `commit()` y retorna una lista de diccionarios (`list[dict]`), o una lista vacía `[]` si la consulta no devuelve descripción de columnas.
