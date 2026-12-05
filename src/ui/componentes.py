"""Componentes gráficos personalizados en Tkinter puro.

Implementa tarjetas con bordes redondeados, campos de entrada, botones primario
y secundario y tabla de movimientos estilizada sin dependencias externas.
"""

from collections.abc import Callable
import tkinter as tk
from tkinter import ttk

from src.models.movimiento import Movimiento
from src.ui.estilos import Colores, Tipografia


def dibujar_rectangulo_redondeado(
    canvas: tk.Canvas,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    radio: float,
    fill: str,
    outline: str = "",
    width: int = 1,
) -> None:
    """Dibuja un rectángulo con esquinas circulares precisas en un Canvas."""
    if x2 <= x1 or y2 <= y1:
        return

    r = min(radio, (x2 - x1) / 2, (y2 - y1) / 2)
    d = 2 * r

    # Relleno interior mediante 4 círculos en las esquinas y 2 rectángulos cruzados
    if fill:
        canvas.create_oval(x1, y1, x1 + d, y1 + d, fill=fill, outline="")
        canvas.create_oval(x2 - d, y1, x2, y1 + d, fill=fill, outline="")
        canvas.create_oval(x1, y2 - d, x1 + d, y2, fill=fill, outline="")
        canvas.create_oval(x2 - d, y2 - d, x2, y2, fill=fill, outline="")
        canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline="")
        canvas.create_rectangle(x1, y1 + r, x2, y2 - r, fill=fill, outline="")

    # Contorno nítido mediante 4 arcos y 4 segmentos rectos
    if outline and width > 0:
        canvas.create_arc(
            x1, y1, x1 + d, y1 + d,
            start=90, extent=90, style=tk.ARC, outline=outline, width=width,
        )
        canvas.create_arc(
            x2 - d, y1, x2, y1 + d,
            start=0, extent=90, style=tk.ARC, outline=outline, width=width,
        )
        canvas.create_arc(
            x1, y2 - d, x1 + d, y2,
            start=180, extent=90, style=tk.ARC, outline=outline, width=width,
        )
        canvas.create_arc(
            x2 - d, y2 - d, x2, y2,
            start=270, extent=90, style=tk.ARC, outline=outline, width=width,
        )
        canvas.create_line(x1 + r, y1, x2 - r, y1, fill=outline, width=width)
        canvas.create_line(x1 + r, y2, x2 - r, y2, fill=outline, width=width)
        canvas.create_line(x1, y1 + r, x1, y2 - r, fill=outline, width=width)
        canvas.create_line(x2, y1 + r, x2, y2 - r, fill=outline, width=width)


class TarjetaRedondeada(tk.Canvas):
    """Contenedor tipo tarjeta con fondo blanco y borde redondeado sutil."""

    def __init__(
        self,
        parent: tk.Misc,
        fondo_exterior: str = Colores.FONDO_VENTANA,
        fondo_interior: str = Colores.FONDO_TARJETA,
        color_borde: str = Colores.BORDE_TARJETA,
        radio: int = 7,
        padding_x: int = 18,
        padding_y: int = 16,
        altura_fija: int | None = None,
    ) -> None:
        super().__init__(
            parent,
            bg=fondo_exterior,
            highlightthickness=0,
            bd=0,
            height=altura_fija if altura_fija is not None else 100,
        )
        self._fondo_interior = fondo_interior
        self._color_borde = color_borde
        self._radio = radio
        self._padding_x = padding_x
        self._padding_y = padding_y
        self._altura_fija = altura_fija

        self.contenido = tk.Frame(self, bg=fondo_interior)
        self._ventana_id = self.create_window(
            padding_x, padding_y, anchor="nw", window=self.contenido
        )

        self.bind("<Configure>", self._redibujar)
        if altura_fija is None:
            self.contenido.bind("<Configure>", self._ajustar_altura_contenido)

    def _ajustar_altura_contenido(self, _evento: tk.Event) -> None:
        altura_req = self.contenido.winfo_reqheight() + (self._padding_y * 2)
        if altura_req > 20 and int(self.cget("height")) < altura_req:
            self.configure(height=altura_req)

    def _redibujar(self, evento: tk.Event) -> None:
        ancho = max(evento.width, 10)
        alto = max(evento.height, 10)
        self.delete("marco")

        # Redibujar fondo redondeado detrás del frame interior
        self._dibujar_marco(ancho, alto)

        ancho_interior = max(ancho - (self._padding_x * 2), 10)
        alto_interior = max(alto - (self._padding_y * 2), 10)
        self.coords(self._ventana_id, self._padding_x, self._padding_y)
        self.itemconfigure(
            self._ventana_id,
            width=ancho_interior,
            height=alto_interior,
        )

    def _dibujar_marco(self, ancho: int, alto: int) -> None:
        x1, y1, x2, y2 = 1, 1, ancho - 2, alto - 2
        r = min(self._radio, (x2 - x1) / 2, (y2 - y1) / 2)
        d = 2 * r

        fill = self._fondo_interior
        outline = self._color_borde

        self.create_oval(x1, y1, x1 + d, y1 + d, fill=fill, outline="", tags="marco")
        self.create_oval(x2 - d, y1, x2, y1 + d, fill=fill, outline="", tags="marco")
        self.create_oval(x1, y2 - d, x1 + d, y2, fill=fill, outline="", tags="marco")
        self.create_oval(x2 - d, y2 - d, x2, y2, fill=fill, outline="", tags="marco")
        self.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline="", tags="marco")
        self.create_rectangle(x1, y1 + r, x2, y2 - r, fill=fill, outline="", tags="marco")

        self.create_arc(
            x1, y1, x1 + d, y1 + d,
            start=90, extent=90, style=tk.ARC, outline=outline, width=1, tags="marco",
        )
        self.create_arc(
            x2 - d, y1, x2, y1 + d,
            start=0, extent=90, style=tk.ARC, outline=outline, width=1, tags="marco",
        )
        self.create_arc(
            x1, y2 - d, x1 + d, y2,
            start=180, extent=90, style=tk.ARC, outline=outline, width=1, tags="marco",
        )
        self.create_arc(
            x2 - d, y2 - d, x2, y2,
            start=270, extent=90, style=tk.ARC, outline=outline, width=1, tags="marco",
        )
        self.create_line(x1 + r, y1, x2 - r, y1, fill=outline, width=1, tags="marco")
        self.create_line(x1 + r, y2, x2 - r, y2, fill=outline, width=1, tags="marco")
        self.create_line(x1, y1 + r, x1, y2 - r, fill=outline, width=1, tags="marco")
        self.create_line(x2, y1 + r, x2, y2 - r, fill=outline, width=1, tags="marco")
        self.tag_lower("marco")


class EntradaRedondeada(tk.Canvas):
    """Campo de texto de una línea con borde redondeado y resaltado de foco."""

    def __init__(
        self,
        parent: tk.Misc,
        tipografia: Tipografia,
        textvariable: tk.StringVar | None = None,
        ancho: int | None = None,
        alto: int = 38,
        radio: int = 6,
        on_enter: Callable[[], None] | None = None,
    ) -> None:
        kwargs: dict[str, object] = {
            "bg": Colores.FONDO_TARJETA,
            "highlightthickness": 0,
            "bd": 0,
            "height": alto,
            "width": ancho if ancho is not None else 10,
        }
        super().__init__(parent, **kwargs)

        self._radio = radio
        self._color_borde = Colores.ENTRADA_BORDE
        self._grosor_borde = 1
        self._on_enter = on_enter

        self.entry = tk.Entry(
            self,
            textvariable=textvariable,
            font=tipografia.entrada,
            fg=Colores.TEXTO_PRINCIPAL,
            bg=Colores.ENTRADA_BG,
            insertbackground=Colores.TEXTO_PRINCIPAL,
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0,
        )
        self._entry_id = self.create_window(12, alto // 2, anchor="w", window=self.entry)

        self.bind("<Configure>", self._redibujar)
        self.bind("<Button-1>", lambda _e: self.entry.focus_set())
        self.entry.bind("<FocusIn>", self._al_enfocar)
        self.entry.bind("<FocusOut>", self._al_desenfocar)
        if on_enter is not None:
            self.entry.bind("<Return>", self._al_presionar_enter)

    def _al_enfocar(self, _evento: tk.Event) -> None:
        self._color_borde = Colores.ENTRADA_BORDE_FOCO
        self._grosor_borde = 2
        self._dibujar_actual()

    def _al_desenfocar(self, _evento: tk.Event) -> None:
        self._color_borde = Colores.ENTRADA_BORDE
        self._grosor_borde = 1
        self._dibujar_actual()

    def _al_presionar_enter(self, _evento: tk.Event) -> str:
        if self._on_enter is not None:
            self._on_enter()
        return "break"

    def _redibujar(self, _evento: tk.Event) -> None:
        self._dibujar_actual()

    def _dibujar_actual(self) -> None:
        ancho = max(self.winfo_width(), 20)
        alto = max(self.winfo_height(), 20)
        self.delete("borde")

        x1, y1, x2, y2 = 1, 1, ancho - 2, alto - 2
        r = min(self._radio, (x2 - x1) / 2, (y2 - y1) / 2)
        d = 2 * r
        fill = Colores.ENTRADA_BG
        outline = self._color_borde
        w = self._grosor_borde

        self.create_oval(x1, y1, x1 + d, y1 + d, fill=fill, outline="", tags="borde")
        self.create_oval(x2 - d, y1, x2, y1 + d, fill=fill, outline="", tags="borde")
        self.create_oval(x1, y2 - d, x1 + d, y2, fill=fill, outline="", tags="borde")
        self.create_oval(x2 - d, y2 - d, x2, y2, fill=fill, outline="", tags="borde")
        self.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline="", tags="borde")
        self.create_rectangle(x1, y1 + r, x2, y2 - r, fill=fill, outline="", tags="borde")

        self.create_arc(
            x1, y1, x1 + d, y1 + d,
            start=90, extent=90, style=tk.ARC, outline=outline, width=w, tags="borde",
        )
        self.create_arc(
            x2 - d, y1, x2, y1 + d,
            start=0, extent=90, style=tk.ARC, outline=outline, width=w, tags="borde",
        )
        self.create_arc(
            x1, y2 - d, x1 + d, y2,
            start=180, extent=90, style=tk.ARC, outline=outline, width=w, tags="borde",
        )
        self.create_arc(
            x2 - d, y2 - d, x2, y2,
            start=270, extent=90, style=tk.ARC, outline=outline, width=w, tags="borde",
        )
        self.create_line(x1 + r, y1, x2 - r, y1, fill=outline, width=w, tags="borde")
        self.create_line(x1 + r, y2, x2 - r, y2, fill=outline, width=w, tags="borde")
        self.create_line(x1, y1 + r, x1, y2 - r, fill=outline, width=w, tags="borde")
        self.create_line(x2, y1 + r, x2, y2 - r, fill=outline, width=w, tags="borde")
        self.tag_lower("borde")

        self.coords(self._entry_id, 12, alto // 2)
        self.itemconfigure(self._entry_id, width=max(ancho - 24, 10))


class BotonRedondeado(tk.Canvas):
    """Botón interactivo con bordes redondeados, variantes primaria y secundaria."""

    def __init__(
        self,
        parent: tk.Misc,
        texto: str,
        tipografia: Tipografia,
        comando: Callable[[], None],
        variante: str = "primario",
        ancho: int = 140,
        alto: int = 38,
        radio: int = 6,
    ) -> None:
        super().__init__(
            parent,
            width=ancho,
            height=alto,
            bg=Colores.FONDO_TARJETA,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
            takefocus=True,
        )
        self._texto = texto
        self._fuente = tipografia.boton
        self._comando = comando
        self._radio = radio
        self._presionado = False
        self._encima = False

        if variante == "primario":
            self._bg_normal = Colores.BOTON_PRIMARIO_BG
            self._bg_hover = Colores.BOTON_PRIMARIO_HOVER
            self._bg_activo = Colores.BOTON_PRIMARIO_ACTIVO
            self._fg = Colores.BOTON_PRIMARIO_FG
            self._borde = ""
        else:
            self._bg_normal = Colores.BOTON_SECUNDARIO_BG
            self._bg_hover = Colores.BOTON_SECUNDARIO_HOVER
            self._bg_activo = Colores.BOTON_SECUNDARIO_ACTIVO
            self._fg = Colores.BOTON_SECUNDARIO_FG
            self._borde = Colores.BOTON_SECUNDARIO_BORDE

        self.bind("<Configure>", lambda _e: self._dibujar())
        self.bind("<Enter>", self._al_entrar)
        self.bind("<Leave>", self._al_salir)
        self.bind("<ButtonPress-1>", self._al_presionar)
        self.bind("<ButtonRelease-1>", self._al_soltar)
        self.bind("<Return>", lambda _e: self._comando())
        self.bind("<space>", lambda _e: self._comando())

        self._dibujar()

    def _dibujar(self) -> None:
        ancho = max(self.winfo_width(), int(self.cget("width")))
        alto = max(self.winfo_height(), int(self.cget("height")))
        self.delete("all")

        if self._presionado:
            fill = self._bg_activo
        elif self._encima:
            fill = self._bg_hover
        else:
            fill = self._bg_normal

        dibujar_rectangulo_redondeado(
            self,
            1,
            1,
            ancho - 2,
            alto - 2,
            self._radio,
            fill=fill,
            outline=self._borde,
            width=1 if self._borde else 0,
        )
        self.create_text(
            14,
            alto / 2,
            text=self._texto,
            fill=self._fg,
            font=self._fuente,
            anchor="w",
        )

    def _al_entrar(self, _evento: tk.Event) -> None:
        self._encima = True
        self._dibujar()

    def _al_salir(self, _evento: tk.Event) -> None:
        self._encima = False
        self._presionado = False
        self._dibujar()

    def _al_presionar(self, _evento: tk.Event) -> None:
        self._presionado = True
        self._dibujar()

    def _al_soltar(self, evento: tk.Event) -> None:
        dentro = 0 <= evento.x <= self.winfo_width() and 0 <= evento.y <= self.winfo_height()
        self._presionado = False
        self._dibujar()
        if dentro:
            self._comando()


class TablaMovimientos(tk.Frame):
    """Tabla limpia y desplazable para mostrar el historial de movimientos.

    Replica exactamente la estructura visual de 4 columnas:
    Fecha y hora | Operación | Importe (MXN) | Saldo (MXN),
    con encabezado azul grisáceo claro y líneas divisorias horizontales.
    """

    COLUMNAS = (
        ("Fecha y hora", 0.34),
        ("Operación", 0.24),
        ("Importe (MXN)", 0.21),
        ("Saldo (MXN)", 0.21),
    )

    def __init__(self, parent: tk.Misc, tipografia: Tipografia) -> None:
        super().__init__(parent, bg=Colores.FONDO_TARJETA)
        self._tipografia = tipografia
        self._movimientos: list[Movimiento] = []

        self._construir_encabezado()
        self._construir_cuerpo()

    def _construir_encabezado(self) -> None:
        self._header = tk.Frame(self, bg=Colores.TABLA_ENCABEZADO_BG, height=34)
        self._header.pack(fill="x")
        self._header.pack_propagate(False)

        x_rel = 0.0
        for titulo, peso in self.COLUMNAS:
            lbl = tk.Label(
                self._header,
                text=titulo,
                bg=Colores.TABLA_ENCABEZADO_BG,
                fg=Colores.TEXTO_PRINCIPAL,
                font=self._tipografia.tabla_encabezado,
                anchor="w",
                padx=14,
            )
            lbl.place(relx=x_rel, rely=0.0, relwidth=peso, relheight=1.0)
            x_rel += peso

    def _construir_cuerpo(self) -> None:
        contenedor = tk.Frame(self, bg=Colores.FONDO_TARJETA)
        contenedor.pack(fill="both", expand=True)

        self._canvas = tk.Canvas(
            contenedor,
            bg=Colores.FONDO_TARJETA,
            highlightthickness=0,
            bd=0,
        )
        self._scrollbar = ttk.Scrollbar(
            contenedor, orient="vertical", command=self._canvas.yview
        )
        self._canvas.configure(yscrollcommand=self._scrollbar.set)

        self._canvas.pack(side="left", fill="both", expand=True)

        self._frame_filas = tk.Frame(self._canvas, bg=Colores.FONDO_TARJETA)
        self._ventana_filas = self._canvas.create_window(
            (0, 0), window=self._frame_filas, anchor="nw"
        )

        self._frame_filas.bind("<Configure>", self._actualizar_scroll)
        self._canvas.bind("<Configure>", self._ajustar_ancho_filas)

        # Desplazamiento con rueda del ratón (Windows, macOS y Linux)
        self._canvas.bind("<Enter>", self._vincular_rueda)
        self._canvas.bind("<Leave>", self._desvincular_rueda)

    def actualizar_movimientos(self, movimientos: list[Movimiento]) -> None:
        """Reemplaza el contenido de la tabla con los movimientos indicados."""
        self._movimientos = list(movimientos)
        for widget in self._frame_filas.winfo_children():
            widget.destroy()

        if not self._movimientos:
            vacio = tk.Label(
                self._frame_filas,
                text="Sin movimientos registrados para esta cuenta.",
                bg=Colores.FONDO_TARJETA,
                fg=Colores.TEXTO_SECUNDARIO,
                font=self._tipografia.tabla_celda,
                anchor="w",
                padx=14,
                pady=14,
            )
            vacio.pack(fill="x")
        else:
            total = len(self._movimientos)
            for indice, mov in enumerate(self._movimientos):
                fila = tk.Frame(
                    self._frame_filas,
                    bg=Colores.FONDO_TARJETA,
                    height=36,
                )
                fila.pack(fill="x")
                fila.pack_propagate(False)

                valores = (
                    mov.fecha_hora,
                    mov.tipo_operacion.value,
                    mov.importe_formateado,
                    mov.saldo_resultante_formateado,
                )
                x_rel = 0.0
                for valor, (_, peso) in zip(valores, self.COLUMNAS):
                    celda = tk.Label(
                        fila,
                        text=valor,
                        bg=Colores.FONDO_TARJETA,
                        fg=Colores.TEXTO_PRINCIPAL,
                        font=self._tipografia.tabla_celda,
                        anchor="w",
                        padx=14,
                    )
                    celda.place(relx=x_rel, rely=0.0, relwidth=peso, relheight=1.0)
                    x_rel += peso

                if indice < total - 1:
                    divisor = tk.Frame(
                        self._frame_filas,
                        bg=Colores.TABLA_DIVISOR,
                        height=1,
                    )
                    divisor.pack(fill="x")

        self._canvas.yview_moveto(0.0)
        self.after_idle(self._actualizar_scroll)

    def _ajustar_ancho_filas(self, evento: tk.Event) -> None:
        self._canvas.itemconfigure(self._ventana_filas, width=evento.width)
        self._actualizar_scroll()

    def _actualizar_scroll(self, _evento: tk.Event | None = None) -> None:
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))
        alto_contenido = self._frame_filas.winfo_reqheight()
        alto_visible = self._canvas.winfo_height()
        if alto_contenido > alto_visible and alto_visible > 10:
            if not self._scrollbar.winfo_ismapped():
                self._scrollbar.pack(side="right", fill="y")
        else:
            if self._scrollbar.winfo_ismapped():
                self._scrollbar.pack_forget()

    def _vincular_rueda(self, _evento: tk.Event) -> None:
        self._canvas.bind_all("<MouseWheel>", self._al_mover_rueda)
        self._canvas.bind_all("<Button-4>", self._al_mover_rueda_linux)
        self._canvas.bind_all("<Button-5>", self._al_mover_rueda_linux)

    def _desvincular_rueda(self, _evento: tk.Event) -> None:
        self._canvas.unbind_all("<MouseWheel>")
        self._canvas.unbind_all("<Button-4>")
        self._canvas.unbind_all("<Button-5>")

    def _al_mover_rueda(self, evento: tk.Event) -> None:
        if self._scrollbar.winfo_ismapped():
            self._canvas.yview_scroll(int(-1 * (evento.delta / 120)), "units")

    def _al_mover_rueda_linux(self, evento: tk.Event) -> None:
        if self._scrollbar.winfo_ismapped():
            direccion = -1 if evento.num == 4 else 1
            self._canvas.yview_scroll(direccion, "units")
