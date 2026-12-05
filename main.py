"""Punto de entrada principal del sistema bancario de escritorio."""

from pathlib import Path
import sys
import tkinter as tk

from src.database.conexion import RUTA_BD_POR_DEFECTO, GestorConexionSQLite
from src.database.repositorio_bancario import RepositorioBancario
from src.services.servicio_bancario import ServicioBancario
from src.ui.ventana_principal import VentanaBancaria


def iniciar_aplicacion(ruta_bd: Path | str | None = None) -> None:
    """Ensambla las capas de persistencia, negocio e interfaz gráfica."""
    gestor = GestorConexionSQLite(ruta_bd or RUTA_BD_POR_DEFECTO)
    repositorio = RepositorioBancario(gestor)
    servicio = ServicioBancario(repositorio)

    raiz = tk.Tk()
    VentanaBancaria(raiz, servicio)
    raiz.mainloop()


if __name__ == "__main__":
    ruta_personalizada = sys.argv[1] if len(sys.argv) > 1 else None
    iniciar_aplicacion(ruta_personalizada)
