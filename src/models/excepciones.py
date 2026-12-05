"""Excepciones del dominio bancario.

Define una jerarquía de errores de negocio para separar claramente las
validaciones bancarias de los detalles técnicos de la base de datos o la GUI.
"""


class ErrorBancario(Exception):
    """Excepción base para cualquier error controlado del sistema bancario."""


class TitularInvalidoError(ErrorBancario):
    """Se lanza cuando el nombre del titular está vacío, incompleto o es inválido."""


class ImporteInvalidoError(ErrorBancario):
    """Se lanza cuando el importe no es un número positivo con hasta dos decimales."""


class CuentaNoEncontradaError(ErrorBancario):
    """Se lanza cuando se intenta consultar u operar una cuenta inexistente."""


class CuentaNoSeleccionadaError(ErrorBancario):
    """Se lanza cuando se intenta operar sin haber seleccionado una cuenta."""


class SaldoInsuficienteError(ErrorBancario):
    """Se lanza cuando el importe de retiro supera el saldo disponible."""


class ErrorPersistenciaError(ErrorBancario):
    """Se lanza cuando ocurre un fallo al leer o escribir en la base de datos SQLite."""
