"""Gestión de conexiones SQLite e inicialización del esquema relacional."""

from pathlib import Path
import sqlite3

from src.models.excepciones import ErrorPersistenciaError

RUTA_RAIZ_PROYECTO = Path(__file__).resolve().parents[2]
RUTA_BD_POR_DEFECTO = RUTA_RAIZ_PROYECTO / "data" / "banco.db"
RUTA_ESQUEMA_SQL = Path(__file__).resolve().parent / "schema.sql"


class GestorConexionSQLite:
    """Administra la conexión a SQLite y garantiza la creación del esquema.

    Utiliza `isolation_level=None` (modo autocommit gestionado manualmente) para
    permitir transacciones explícitas (`BEGIN IMMEDIATE` / `COMMIT` / `ROLLBACK`)
    y activa siempre la verificación de llaves foráneas (`PRAGMA foreign_keys = ON`).
    """

    def __init__(self, ruta_bd: Path | str | None = None) -> None:
        self.ruta_bd = Path(ruta_bd) if ruta_bd is not None else RUTA_BD_POR_DEFECTO

    def obtener_conexion(self) -> sqlite3.Connection:
        """Abre y configura una conexión nueva hacia la base de datos SQLite."""
        try:
            self.ruta_bd.parent.mkdir(parents=True, exist_ok=True)
            conexion = sqlite3.connect(
                str(self.ruta_bd),
                isolation_level=None,
                timeout=10.0,
            )
            conexion.row_factory = sqlite3.Row
            conexion.execute("PRAGMA foreign_keys = ON;")
            return conexion
        except sqlite3.Error as exc:
            raise ErrorPersistenciaError(
                f"No se pudo conectar con la base de datos SQLite: {exc}"
            ) from exc

    def inicializar_esquema(self) -> None:
        """Ejecuta el archivo schema.sql para crear tablas e índices si no existen."""
        try:
            script_sql = RUTA_ESQUEMA_SQL.read_text(encoding="utf-8")
            with self.obtener_conexion() as conexion:
                conexion.executescript(script_sql)
        except (OSError, sqlite3.Error) as exc:
            raise ErrorPersistenciaError(
                f"No se pudo inicializar el esquema de la base de datos: {exc}"
            ) from exc
