"""Paleta de colores, tipografías y constantes visuales de la aplicación.

Los colores y proporciones siguen exactamente el diseño de referencia del
sistema bancario de escritorio para mantener una apariencia limpia y coherente
en Windows, macOS y Linux.
"""

import tkinter as tk
from tkinter import font as tkfont


class Colores:
    """Paleta oficial de colores de la interfaz."""

    FONDO_VENTANA = "#F5F7FA"
    FONDO_TARJETA = "#FFFFFF"
    BORDE_TARJETA = "#C8D2DE"

    ENTRADA_BG = "#FFFFFF"
    ENTRADA_BORDE = "#C8D2DE"
    ENTRADA_BORDE_FOCO = "#23549A"

    TEXTO_PRINCIPAL = "#182B40"
    TEXTO_SECUNDARIO = "#52657A"

    BOTON_PRIMARIO_BG = "#23549A"
    BOTON_PRIMARIO_HOVER = "#1C447E"
    BOTON_PRIMARIO_ACTIVO = "#153666"
    BOTON_PRIMARIO_FG = "#FFFFFF"

    BOTON_SECUNDARIO_BG = "#F6F8FB"
    BOTON_SECUNDARIO_HOVER = "#EBF0F6"
    BOTON_SECUNDARIO_ACTIVO = "#DCE5F0"
    BOTON_SECUNDARIO_BORDE = "#B9C7D7"
    BOTON_SECUNDARIO_FG = "#182B40"

    TABLA_ENCABEZADO_BG = "#E3EAF3"
    TABLA_DIVISOR = "#D6DFE9"
    TABLA_FILA_HOVER = "#F8FAFC"

    ESTADO_EXITO = "#226043"
    ESTADO_ERROR = "#B42318"
    ESTADO_INFO = "#4A5B6E"


def seleccionar_familia_tipografica(raiz: tk.Misc) -> str:
    """Elige la fuente sans-serif más adecuada disponible en el sistema operativo."""
    disponibles = set(tkfont.families(raiz))
    candidatas = (
        "Segoe UI",
        "DejaVu Sans",
        "Liberation Sans",
        "SF Pro Text",
        "Helvetica Neue",
        "Arial",
    )
    for familia in candidatas:
        if familia in disponibles:
            return familia
    return "TkDefaultFont"


class Tipografia:
    """Conjunto de fuentes utilizadas en los distintos niveles jerárquicos."""

    def __init__(self, raiz: tk.Misc) -> None:
        self.familia = seleccionar_familia_tipografica(raiz)
        self.titulo_principal = (self.familia, 22, "bold")
        self.titulo_tarjeta = (self.familia, 14, "bold")
        self.etiqueta = (self.familia, 11)
        self.titular = (self.familia, 13, "bold")
        self.saldo = (self.familia, 22, "bold")
        self.entrada = (self.familia, 12)
        self.boton = (self.familia, 11, "bold")
        self.tabla_encabezado = (self.familia, 10, "bold")
        self.tabla_celda = (self.familia, 11)
        self.estado = (self.familia, 10)
