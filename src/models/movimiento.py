"""Modelo de dominio para los movimientos bancarios."""

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum

from src.models.cuenta import formatear_moneda


class TipoOperacion(str, Enum):
    """Tipos de operaciones soportadas por una cuenta bancaria."""

    DEPOSITO = "Depósito"
    RETIRO = "Retiro"


@dataclass(frozen=True)
class Movimiento:
    """Representa un movimiento individual asociado a una cuenta bancaria.

    Attributes:
        id: Identificador interno del movimiento en SQLite.
        cuenta_id: Llave foránea hacia la cuenta propietaria del movimiento.
        tipo_operacion: Tipo de operación realizada (Depósito o Retiro).
        importe: Monto de la operación con precisión exacta Decimal.
        saldo_resultante: Saldo disponible inmediatamente después de la operación.
        fecha_hora: Fecha y hora del movimiento en formato 'DD/MM/YYYY HH:MM'.
    """

    id: int
    cuenta_id: int
    tipo_operacion: TipoOperacion
    importe: Decimal
    saldo_resultante: Decimal
    fecha_hora: str

    @property
    def importe_formateado(self) -> str:
        """Devuelve el importe formateado como moneda MXN."""
        return formatear_moneda(self.importe)

    @property
    def saldo_resultante_formateado(self) -> str:
        """Devuelve el saldo resultante formateado como moneda MXN."""
        return formatear_moneda(self.saldo_resultante)
