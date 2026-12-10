from functools import wraps
import turso_serverless


def require_table(method):
    """Ensure a table has been set before running query builder methods."""
    @wraps(method)
    def wrapper(self, *args, **kwargs):
        if not self._table:
            raise ValueError("Table is required. Call .table(name) first.")
        return method(self, *args, **kwargs)
    return wrapper


class QueryBuilder:

    def __init__(self, conn):
        self._conn = conn
        self._table = None
        self._sql = None
        self._args = []
        self._wheres = []

    def table(self, table: str):
        if not isinstance(table, str) or not table.strip():
            raise ValueError("Table name must be a non-empty string.")
        self._table = table

        if self._sql is None:
            self._sql = f"SELECT * FROM {table}"
        return self

    @require_table
    def select(self, columns="*"):
        self._sql = f"SELECT {columns} FROM {self._table}"
        return self

    @require_table
    def insert(self, data: dict):
        cols = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        self._sql = f"INSERT INTO {self._table} ({cols}) VALUES ({placeholders}) RETURNING *"
        self._args = list(data.values())
        return self

    @require_table
    def where(self, column: str, value):
        self._wheres.append(f"{column} = ?")
        self._args.append(value)
        return self

    @require_table
    def execute(self):
        sql = self._sql
        if self._wheres:
            sql += " WHERE " # pyright: ignore
            sql += " AND ".join(self._wheres)

        cur = self._conn.execute(sql, tuple(self._args))
        if not cur.description:
            self._conn.commit()
            return []
        cols = [col[0] for col in cur.description]
        rows = [dict(zip(cols, row)) for row in cur.fetchall()]
        self._conn.commit()
        return rows
