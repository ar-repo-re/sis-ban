"""Capa de reglas de negocio y casos de uso del sistema bancario."""

from collections.abc import Callable
from datetime import datetime
from decimal import Decimal, InvalidOperation
import re

from src.database.repositorio_bancario import RepositorioBancario
from src.models.cuenta import Cuenta
from src.models.excepciones import (
    CuentaNoEncontradaError,
    CuentaNoSeleccionadaError,
    ImporteInvalidoError,
    TitularInvalidoError,
)
from src.models.movimiento import Movimiento, TipoOperacion

PATRON_TITULAR_VALIDO = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' -]+$")
PATRON_IMPORTE_VALIDO = re.compile(
    r"^\$?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?$"
)
PATRON_IMPORTE_EXCESO_DECIMALES = re.compile(
    r"^\$?(?:\d{1,3}(?:,\d{3})+|\d+)\.\d{3,}$"
)
PATRON_IMPORTE_NEGATIVO = re.compile(r"^-\$?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?$")


class ServicioBancario:
    """Encapsula las reglas bancarias y coordina los modelos con el repositorio.

    Responsabilidades:
    - Validar datos de entrada (titular completo, número de cuenta e importes).
    - Ejecutar apertura de cuentas, consultas, depósitos, retiros e historial.
    - Mantener la interfaz gráfica desacoplada de SQLite.
    """

    def __init__(
        self,
        repositorio: RepositorioBancario,
        reloj: Callable[[], datetime] | None = None,
    ) -> None:
        self._repositorio = repositorio
        self._reloj = reloj or datetime.now

    def abrir_cuenta(self, nombre_titular: str) -> Cuenta:
        """Valida el titular y abre una nueva cuenta con saldo inicial $0.00."""
        titular_normalizado = self.validar_titular(nombre_titular)
        fecha_actual = self._obtener_fecha_hora_actual()
        return self._repositorio.crear_cuenta(titular_normalizado, fecha_actual)

    def consultar_cuenta(self, numero_cuenta: str) -> tuple[Cuenta, list[Movimiento]]:
        """Busca una cuenta por su número y devuelve la cuenta con su historial."""
        numero_limpio = self.validar_numero_cuenta(numero_cuenta)
        cuenta = self._repositorio.obtener_cuenta_por_numero(numero_limpio)
        if cuenta is None:
            raise CuentaNoEncontradaError(f"La cuenta '{numero_limpio}' no existe.")
        movimientos = self._repositorio.obtener_movimientos(cuenta.id)
        return cuenta, movimientos

    def listar_cuentas(self) -> list[Cuenta]:
        """Devuelve la lista de todas las cuentas registradas."""
        return self._repositorio.listar_cuentas()

    def depositar(
        self, numero_cuenta: str | None, importe_texto: str
    ) -> tuple[Cuenta, Movimiento, list[Movimiento]]:
        """Valida el importe y registra un depósito en la cuenta indicada."""
        numero_limpio = self._exigir_cuenta_seleccionada(numero_cuenta)
        importe = self.validar_importe(importe_texto)
        fecha_actual = self._obtener_fecha_hora_actual()
        cuenta, movimiento = self._repositorio.registrar_operacion(
            numero_cuenta=numero_limpio,
            tipo_operacion=TipoOperacion.DEPOSITO,
            importe=importe,
            fecha_hora=fecha_actual,
        )
        movimientos = self._repositorio.obtener_movimientos(cuenta.id)
        return cuenta, movimiento, movimientos

    def retirar(
        self, numero_cuenta: str | None, importe_texto: str
    ) -> tuple[Cuenta, Movimiento, list[Movimiento]]:
        """Valida importe y fondos disponibles, y registra un retiro."""
        numero_limpio = self._exigir_cuenta_seleccionada(numero_cuenta)
        importe = self.validar_importe(importe_texto)
        fecha_actual = self._obtener_fecha_hora_actual()
        cuenta, movimiento = self._repositorio.registrar_operacion(
            numero_cuenta=numero_limpio,
            tipo_operacion=TipoOperacion.RETIRO,
            importe=importe,
            fecha_hora=fecha_actual,
        )
        movimientos = self._repositorio.obtener_movimientos(cuenta.id)
        return cuenta, movimiento, movimientos

    @staticmethod
    def validar_titular(nombre_titular: str) -> str:
        """Valida que el nombre del titular esté completo y tenga formato válido."""
        if not isinstance(nombre_titular, str):
            raise TitularInvalidoError("Ingresa el nombre completo del titular.")

        limpio = " ".join(nombre_titular.strip().split())
        if not limpio:
            raise TitularInvalidoError("Ingresa el nombre completo del titular.")

        if not PATRON_TITULAR_VALIDO.match(limpio):
            raise TitularInvalidoError(
                "El nombre del titular solo puede contener letras y espacios."
            )

        palabras = [p for p in limpio.split(" ") if p]
        if len(palabras) < 2 or any(len(p.replace("-", "").replace("'", "")) < 2 for p in palabras):
            raise TitularInvalidoError(
                "El nombre del titular debe estar completo (nombre y apellido)."
            )

        return limpio

    @staticmethod
    def validar_numero_cuenta(numero_cuenta: str) -> str:
        """Valida que el número de cuenta no esté vacío."""
        if not isinstance(numero_cuenta, str):
            raise CuentaNoEncontradaError("Ingresa un número de cuenta válido.")
        limpio = numero_cuenta.strip()
        if not limpio:
            raise CuentaNoEncontradaError("Ingresa un número de cuenta para consultar.")
        return limpio

    @staticmethod
    def _exigir_cuenta_seleccionada(numero_cuenta: str | None) -> str:
        if numero_cuenta is None or not str(numero_cuenta).strip():
            raise CuentaNoSeleccionadaError(
                "Selecciona o consulta una cuenta antes de realizar una operación."
            )
        return str(numero_cuenta).strip()

    @staticmethod
    def validar_importe(importe_texto: str | Decimal | int | float) -> Decimal:
        """Valida que el importe sea positivo y tenga como máximo dos decimales."""
        if isinstance(importe_texto, Decimal):
            texto = format(importe_texto, "f")
        elif isinstance(importe_texto, (int, float)):
            texto = str(importe_texto)
        elif isinstance(importe_texto, str):
            texto = importe_texto.strip()
        else:
            raise ImporteInvalidoError(
                "Importe inválido. Ingresa una cantidad positiva con hasta dos decimales."
            )

        if not texto:
            raise ImporteInvalidoError(
                "Ingresa un importe positivo mayor a $0.00."
            )

        if PATRON_IMPORTE_NEGATIVO.match(texto):
            raise ImporteInvalidoError(
                "El importe debe ser un número positivo mayor a $0.00."
            )

        if PATRON_IMPORTE_EXCESO_DECIMALES.match(texto):
            raise ImporteInvalidoError(
                "El importe solo puede tener hasta dos decimales."
            )

        if not PATRON_IMPORTE_VALIDO.match(texto):
            raise ImporteInvalidoError(
                "Importe inválido. Ingresa un número positivo con hasta dos decimales."
            )

        texto_numerico = texto.lstrip("$").replace(",", "")
        try:
            monto = Decimal(texto_numerico)
        except InvalidOperation as exc:
            raise ImporteInvalidoError(
                "Importe inválido. Ingresa un número positivo con hasta dos decimales."
            ) from exc

        if monto <= Decimal("0"):
            raise ImporteInvalidoError(
                "El importe debe ser un número positivo mayor a $0.00."
            )

        return monto.quantize(Decimal("0.01"))

    def _obtener_fecha_hora_actual(self) -> str:
        """Devuelve la fecha y hora formateada como 'DD/MM/YYYY HH:MM'."""
        return self._reloj().strftime("%d/%m/%Y %H:%M")
