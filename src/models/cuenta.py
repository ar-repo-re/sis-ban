"""Modelo de dominio para cuentas bancarias."""

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

CENTAVOS_POR_PESO = Decimal("100")
DOS_DECIMALES = Decimal("0.01")


def centavos_a_decimal(centavos: int) -> Decimal:
    """Convierte un monto entero en centavos a Decimal con dos decimales."""
    return (Decimal(centavos) / CENTAVOS_POR_PESO).quantize(
        DOS_DECIMALES, rounding=ROUND_HALF_UP
    )


def decimal_a_centavos(monto: Decimal) -> int:
    """Convierte un Decimal exacto con hasta dos decimales a centavos enteros."""
    normalizado = monto.quantize(DOS_DECIMALES, rounding=ROUND_HALF_UP)
    return int(normalizado * CENTAVOS_POR_PESO)


def formatear_moneda(monto: Decimal) -> str:
    """Formatea un Decimal como moneda MXN (por ejemplo, '$1,000.00')."""
    normalizado = monto.quantize(DOS_DECIMALES, rounding=ROUND_HALF_UP)
    return f"${normalizado:,.2f}"


@dataclass(frozen=True)
class Cuenta:
    """Representa una cuenta bancaria persistida en el sistema.

    Attributes:
        id: Identificador interno autoincremental en la base de datos.
        numero_cuenta: Código único de la cuenta (por ejemplo, '0001').
        titular: Nombre completo del titular de la cuenta.
        saldo: Saldo disponible expresado con precisión exacta Decimal.
        fecha_apertura: Fecha y hora de creación en formato 'DD/MM/YYYY HH:MM'.
    """

    id: int
    numero_cuenta: str
    titular: str
    saldo: Decimal
    fecha_apertura: str

    @property
    def saldo_formateado(self) -> str:
        """Devuelve el saldo formateado con signo de pesos y separador de miles."""
        return formatear_moneda(self.saldo)
