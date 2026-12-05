"""Ventana principal del sistema bancario de escritorio en Tkinter."""

import tkinter as tk

from src.models.cuenta import Cuenta
from src.models.excepciones import ErrorBancario
from src.models.movimiento import Movimiento
from src.services.servicio_bancario import ServicioBancario
from src.ui.componentes import (
    BotonRedondeado,
    EntradaRedondeada,
    TablaMovimientos,
    TarjetaRedondeada,
)
from src.ui.estilos import Colores, Tipografia


class VentanaBancaria:
    """Interfaz gráfica principal del sistema bancario.

    Delega toda la lógica de validación y persistencia en `ServicioBancario`,
    limitándose a capturar entradas del usuario, invocar casos de uso y
    actualizar los controles visuales y mensajes de estado.
    """

    def __init__(self, raiz: tk.Tk, servicio: ServicioBancario) -> None:
        self.raiz = raiz
        self._servicio = servicio
        self._cuenta_actual: Cuenta | None = None

        self._configurar_ventana()
        self._tipografia = Tipografia(self.raiz)

        self.var_titular = tk.StringVar()
        self.var_numero_cuenta = tk.StringVar()
        self.var_importe = tk.StringVar()
        self.var_titular_mostrado = tk.StringVar(value="Titular: —")
        self.var_saldo_mostrado = tk.StringVar(value="$0.00")
        self.var_estado = tk.StringVar(
            value="Listo. Abre una cuenta nueva o consulta una cuenta existente."
        )

        self._construir_interfaz()
        self.tabla_movimientos.actualizar_movimientos([])

    def _configurar_ventana(self) -> None:
        self.raiz.title("Sistema bancario")
        self.raiz.configure(bg=Colores.FONDO_VENTANA)
        self.raiz.geometry("1140x690")
        self.raiz.minsize(880, 600)

    def _construir_interfaz(self) -> None:
        contenedor = tk.Frame(self.raiz, bg=Colores.FONDO_VENTANA)
        contenedor.pack(fill="both", expand=True, padx=32, pady=(20, 14))

        # Encabezado principal
        tk.Label(
            contenedor,
            text="Operaciones bancarias",
            bg=Colores.FONDO_VENTANA,
            fg=Colores.TEXTO_PRINCIPAL,
            font=self._tipografia.titulo_principal,
            anchor="w",
        ).pack(fill="x", pady=(0, 16))

        # Fila superior: dos tarjetas lado a lado (Abrir cuenta | Consultar cuenta)
        fila_superior = tk.Frame(contenedor, bg=Colores.FONDO_VENTANA)
        fila_superior.pack(fill="x", pady=(0, 18))
        fila_superior.columnconfigure(0, weight=1, uniform="tarjetas_sup")
        fila_superior.columnconfigure(1, weight=1, uniform="tarjetas_sup")

        self._construir_tarjeta_abrir_cuenta(fila_superior)
        self._construir_tarjeta_consultar_cuenta(fila_superior)

        # Fila intermedia: Saldo disponible + Importe + Depositar / Retirar
        self._construir_tarjeta_operaciones(contenedor)

        # Fila inferior: Historial de movimientos
        self._construir_tarjeta_historial(contenedor)

        # Barra inferior de estado
        self.lbl_estado = tk.Label(
            contenedor,
            textvariable=self.var_estado,
            bg=Colores.FONDO_VENTANA,
            fg=Colores.ESTADO_INFO,
            font=self._tipografia.estado,
            anchor="w",
        )
        self.lbl_estado.pack(fill="x", pady=(12, 0))

    def _construir_tarjeta_abrir_cuenta(self, parent: tk.Frame) -> None:
        tarjeta = TarjetaRedondeada(parent, altura_fija=184, padding_y=15)
        tarjeta.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        c = tarjeta.contenido

        tk.Label(
            c,
            text="Abrir cuenta",
            bg=Colores.FONDO_TARJETA,
            fg=Colores.TEXTO_PRINCIPAL,
            font=self._tipografia.titulo_tarjeta,
            anchor="w",
        ).pack(fill="x", pady=(0, 8))

        tk.Label(
            c,
            text="Nombre del titular",
            bg=Colores.FONDO_TARJETA,
            fg=Colores.TEXTO_PRINCIPAL,
            font=self._tipografia.etiqueta,
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        self.entrada_titular = EntradaRedondeada(
            c,
            tipografia=self._tipografia,
            textvariable=self.var_titular,
            alto=38,
            on_enter=self.manejar_crear_cuenta,
        )
        self.entrada_titular.pack(fill="x", pady=(0, 12))

        self.btn_crear_cuenta = BotonRedondeado(
            c,
            texto="Crear cuenta",
            tipografia=self._tipografia,
            comando=self.manejar_crear_cuenta,
            variante="primario",
            ancho=162,
            alto=38,
        )
        self.btn_crear_cuenta.pack(anchor="w")

    def _construir_tarjeta_consultar_cuenta(self, parent: tk.Frame) -> None:
        tarjeta = TarjetaRedondeada(parent, altura_fija=184, padding_y=15)
        tarjeta.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        c = tarjeta.contenido

        tk.Label(
            c,
            text="Consultar cuenta",
            bg=Colores.FONDO_TARJETA,
            fg=Colores.TEXTO_PRINCIPAL,
            font=self._tipografia.titulo_tarjeta,
            anchor="w",
        ).pack(fill="x", pady=(0, 8))

        tk.Label(
            c,
            text="Número de cuenta",
            bg=Colores.FONDO_TARJETA,
            fg=Colores.TEXTO_PRINCIPAL,
            font=self._tipografia.etiqueta,
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        fila_busqueda = tk.Frame(c, bg=Colores.FONDO_TARJETA)
        fila_busqueda.pack(fill="x", pady=(0, 14))

        self.entrada_numero_cuenta = EntradaRedondeada(
            fila_busqueda,
            tipografia=self._tipografia,
            textvariable=self.var_numero_cuenta,
            alto=38,
            on_enter=self.manejar_buscar_cuenta,
        )
        self.entrada_numero_cuenta.pack(side="left", fill="x", expand=True, padx=(0, 12))

        self.btn_buscar = BotonRedondeado(
            fila_busqueda,
            texto="Buscar",
            tipografia=self._tipografia,
            comando=self.manejar_buscar_cuenta,
            variante="secundario",
            ancho=124,
            alto=38,
        )
        self.btn_buscar.pack(side="right")

        self.lbl_titular = tk.Label(
            c,
            textvariable=self.var_titular_mostrado,
            bg=Colores.FONDO_TARJETA,
            fg=Colores.TEXTO_PRINCIPAL,
            font=self._tipografia.titular,
            anchor="w",
        )
        self.lbl_titular.pack(fill="x", pady=(4, 0))

    def _construir_tarjeta_operaciones(self, parent: tk.Frame) -> None:
        tarjeta = TarjetaRedondeada(parent, altura_fija=108, padding_y=15)
        tarjeta.pack(fill="x", pady=(0, 18))
        c = tarjeta.contenido

        # Bloque izquierdo: Saldo disponible
        bloque_saldo = tk.Frame(c, bg=Colores.FONDO_TARJETA, width=300)
        bloque_saldo.pack(side="left", fill="y")
        bloque_saldo.pack_propagate(False)

        tk.Label(
            bloque_saldo,
            text="Saldo disponible",
            bg=Colores.FONDO_TARJETA,
            fg=Colores.TEXTO_PRINCIPAL,
            font=self._tipografia.etiqueta,
            anchor="w",
        ).pack(fill="x", pady=(2, 6))

        self.lbl_saldo = tk.Label(
            bloque_saldo,
            textvariable=self.var_saldo_mostrado,
            bg=Colores.FONDO_TARJETA,
            fg=Colores.TEXTO_PRINCIPAL,
            font=self._tipografia.saldo,
            anchor="w",
        )
        self.lbl_saldo.pack(fill="x")

        # Bloque derecho: Importe + Botones Depositar y Retirar
        bloque_operacion = tk.Frame(c, bg=Colores.FONDO_TARJETA)
        bloque_operacion.pack(side="left", fill="both", expand=True, padx=(12, 0))

        tk.Label(
            bloque_operacion,
            text="Importe (MXN)",
            bg=Colores.FONDO_TARJETA,
            fg=Colores.TEXTO_PRINCIPAL,
            font=self._tipografia.etiqueta,
            anchor="w",
        ).pack(fill="x", pady=(2, 6))

        fila_controles = tk.Frame(bloque_operacion, bg=Colores.FONDO_TARJETA)
        fila_controles.pack(fill="x")

        self.entrada_importe = EntradaRedondeada(
            fila_controles,
            tipografia=self._tipografia,
            textvariable=self.var_importe,
            ancho=240,
            alto=38,
        )
        self.entrada_importe.pack(side="left", padx=(0, 18))

        self.btn_depositar = BotonRedondeado(
            fila_controles,
            texto="Depositar",
            tipografia=self._tipografia,
            comando=self.manejar_depositar,
            variante="primario",
            ancho=140,
            alto=38,
        )
        self.btn_depositar.pack(side="left", padx=(0, 14))

        self.btn_retirar = BotonRedondeado(
            fila_controles,
            texto="Retirar",
            tipografia=self._tipografia,
            comando=self.manejar_retirar,
            variante="secundario",
            ancho=124,
            alto=38,
        )
        self.btn_retirar.pack(side="left")

    def _construir_tarjeta_historial(self, parent: tk.Frame) -> None:
        tarjeta = TarjetaRedondeada(parent, altura_fija=190)
        tarjeta.pack(fill="both", expand=True)
        c = tarjeta.contenido

        tk.Label(
            c,
            text="Historial de movimientos",
            bg=Colores.FONDO_TARJETA,
            fg=Colores.TEXTO_PRINCIPAL,
            font=self._tipografia.titulo_tarjeta,
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        self.tabla_movimientos = TablaMovimientos(c, tipografia=self._tipografia)
        self.tabla_movimientos.pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # Manejadores de eventos de la interfaz
    # ------------------------------------------------------------------

    def manejar_crear_cuenta(self) -> None:
        """Crea una cuenta nueva, la selecciona y actualiza la pantalla."""
        try:
            cuenta = self._servicio.abrir_cuenta(self.var_titular.get())
        except ErrorBancario as exc:
            self._mostrar_estado(f"Error: {exc}", tipo="error")
            return

        self.var_titular.set("")
        self.var_importe.set("")
        self._mostrar_cuenta_en_pantalla(cuenta, [])
        self._mostrar_estado(
            f"Última operación: cuenta {cuenta.numero_cuenta} creada correctamente "
            f"para {cuenta.titular}.",
            tipo="exito",
        )

    def manejar_buscar_cuenta(self) -> None:
        """Busca la cuenta por número y carga su titular, saldo e historial."""
        try:
            cuenta, movimientos = self._servicio.consultar_cuenta(
                self.var_numero_cuenta.get()
            )
        except ErrorBancario as exc:
            self._limpiar_cuenta_mostrada()
            self._mostrar_estado(f"Error: {exc}", tipo="error")
            return

        self._mostrar_cuenta_en_pantalla(cuenta, movimientos)
        self._mostrar_estado(
            f"Última operación: cuenta {cuenta.numero_cuenta} consultada correctamente.",
            tipo="exito",
        )

    def manejar_depositar(self) -> None:
        """Registra un depósito sobre la cuenta seleccionada actualmente."""
        numero = self._resolver_numero_cuenta_activo()
        try:
            cuenta, _mov, movimientos = self._servicio.depositar(
                numero, self.var_importe.get()
            )
        except ErrorBancario as exc:
            self._mostrar_estado(f"Error: {exc}", tipo="error")
            return

        self.var_importe.set("")
        self._mostrar_cuenta_en_pantalla(cuenta, movimientos)
        self._mostrar_estado(
            "Última operación: depósito registrado correctamente.",
            tipo="exito",
        )

    def manejar_retirar(self) -> None:
        """Registra un retiro sobre la cuenta seleccionada actualmente."""
        numero = self._resolver_numero_cuenta_activo()
        try:
            cuenta, _mov, movimientos = self._servicio.retirar(
                numero, self.var_importe.get()
            )
        except ErrorBancario as exc:
            self._mostrar_estado(f"Error: {exc}", tipo="error")
            return

        self.var_importe.set("")
        self._mostrar_cuenta_en_pantalla(cuenta, movimientos)
        self._mostrar_estado(
            "Última operación: retiro registrado correctamente.",
            tipo="exito",
        )

    # ------------------------------------------------------------------
    # Métodos auxiliares de actualización visual
    # ------------------------------------------------------------------

    def _resolver_numero_cuenta_activo(self) -> str | None:
        """Determina qué número de cuenta debe usarse para una operación.

        Si el usuario escribió un número diferente en la caja de búsqueda, se
        toma ese valor para evitar operar por error sobre una cuenta anterior.
        """
        texto_busqueda = self.var_numero_cuenta.get().strip()
        if texto_busqueda:
            return texto_busqueda
        if self._cuenta_actual is not None:
            return self._cuenta_actual.numero_cuenta
        return None

    def _mostrar_cuenta_en_pantalla(
        self, cuenta: Cuenta, movimientos: list[Movimiento]
    ) -> None:
        self._cuenta_actual = cuenta
        self.var_numero_cuenta.set(cuenta.numero_cuenta)
        self.var_titular_mostrado.set(f"Titular: {cuenta.titular}")
        self.var_saldo_mostrado.set(cuenta.saldo_formateado)
        self.tabla_movimientos.actualizar_movimientos(movimientos)

    def _limpiar_cuenta_mostrada(self) -> None:
        self._cuenta_actual = None
        self.var_titular_mostrado.set("Titular: —")
        self.var_saldo_mostrado.set("$0.00")
        self.tabla_movimientos.actualizar_movimientos([])

    def _mostrar_estado(self, mensaje: str, tipo: str = "info") -> None:
        colores = {
            "exito": Colores.ESTADO_EXITO,
            "error": Colores.ESTADO_ERROR,
            "info": Colores.ESTADO_INFO,
        }
        self.lbl_estado.configure(fg=colores.get(tipo, Colores.ESTADO_INFO))
        self.var_estado.set(mensaje)
