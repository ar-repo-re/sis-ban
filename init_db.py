"""Script independiente para inicializar la base de datos SQLite desde cero.

Uso:
    python init_db.py
    python init_db.py ruta/personalizada/banco.db
"""

from pathlib import Path
import sys

from src.database.conexion import RUTA_BD_POR_DEFECTO, GestorConexionSQLite


def main() -> None:
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else RUTA_BD_POR_DEFECTO
    gestor = GestorConexionSQLite(ruta)
    gestor.inicializar_esquema()
    print(f"Base de datos SQLite inicializada correctamente en: {gestor.ruta_bd}")


if __name__ == "__main__":
    main()
