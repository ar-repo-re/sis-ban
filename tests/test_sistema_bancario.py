"""Pruebas unitarias y de integración del sistema bancario de escritorio.

Cubre de forma explícita todos los casos mínimos exigidos en el examen práctico:
1. Apertura de cuenta con validación de titular completo, número único y saldo $0.00.
2. Depósito de $1,000.00 y retiro de $350.00 dejando saldo de $650.00.
3. Rechazo de retiro de $700.00 por saldo insuficiente conservando saldo e historial.
4. Rechazo de importes inválidos (negativos, cero, texto, más de 2 decimales, vacío)
   conservando saldo e historial.
5. Rechazo de consultas u operaciones sobre cuentas inexistentes.
6. Persistencia en SQLite al reiniciar la aplicación (nueva instancia de repositorio/servicio).
7. Retiro exacto del saldo disponible ($650.00) dejando el saldo en $0.00.
8. Atomicidad de transacción ante fallos de base de datos.
"""

from datetime import datetime
from decimal import Decimal
from pathlib import Path
import sqlite3
import tempfile
import unittest

from src.database.conexion import GestorConexionSQLite
from src.database.repositorio_bancario import RepositorioBancario
from src.models.excepciones import (
    CuentaNoEncontradaError,
    CuentaNoSeleccionadaError,
    ErrorPersistenciaError,
    ImporteInvalidoError,
    SaldoInsuficienteError,
    TitularInvalidoError,
)
from src.models.movimiento import TipoOperacion
from src.services.servicio_bancario import ServicioBancario


class TestSistemaBancario(unittest.TestCase):
    """Suite principal de pruebas del flujo bancario completo y casos borde."""

    def setUp(self) -> None:
        self._dir_temporal = tempfile.TemporaryDirectory()
        self.ruta_bd = Path(self._dir_temporal.name) / "banco_pruebas.db"
        self.servicio = self._crear_servicio_nuevo()

    def tearDown(self) -> None:
        self._dir_temporal.cleanup()

    def _crear_servicio_nuevo(self) -> ServicioBancario:
        """Simula el arranque o reinicio completo de la aplicación sobre la misma BD."""
        gestor = GestorConexionSQLite(self.ruta_bd)
        repositorio = RepositorioBancario(gestor)
        return ServicioBancario(
            repositorio,
            reloj=lambda: datetime(2026, 12, 2, 10, 15),
        )

    def test_01_flujo_minimo_completo_y_persistencia_tras_reinicio(self) -> None:
        """Ejecuta el flujo completo de pruebas mínimas del examen paso a paso."""
        # 1. Apertura de cuenta -> inicia en $0.00
        cuenta = self.servicio.abrir_cuenta("Ana López")
        self.assertEqual(cuenta.numero_cuenta, "0001")
        self.assertEqual(cuenta.titular, "Ana López")
        self.assertEqual(cuenta.saldo, Decimal("0.00"))
        self.assertEqual(cuenta.saldo_formateado, "$0.00")

        cuenta_consultada, movs = self.servicio.consultar_cuenta("0001")
        self.assertEqual(cuenta_consultada.saldo, Decimal("0.00"))
        self.assertEqual(len(movs), 0)

        # 2. Depósito de $1,000.00
        cuenta, mov_dep, movs = self.servicio.depositar("0001", "1000.00")
        self.assertEqual(cuenta.saldo, Decimal("1000.00"))
        self.assertEqual(mov_dep.tipo_operacion, TipoOperacion.DEPOSITO)
        self.assertEqual(mov_dep.importe, Decimal("1000.00"))
        self.assertEqual(mov_dep.saldo_resultante, Decimal("1000.00"))
        self.assertEqual(len(movs), 1)

        # 3. Retiro de $350.00 -> saldo $650.00
        cuenta, mov_ret, movs = self.servicio.retirar("0001", "350.00")
        self.assertEqual(cuenta.saldo, Decimal("650.00"))
        self.assertEqual(cuenta.saldo_formateado, "$650.00")
        self.assertEqual(mov_ret.tipo_operacion, TipoOperacion.RETIRO)
        self.assertEqual(mov_ret.importe, Decimal("350.00"))
        self.assertEqual(mov_ret.saldo_resultante, Decimal("650.00"))
        self.assertEqual(len(movs), 2)

        # 4. Intento de retiro de $700.00 (saldo insuficiente) -> rechazado sin cambios
        with self.assertRaises(SaldoInsuficienteError):
            self.servicio.retirar("0001", "700.00")

        cuenta_actual, movs_actuales = self.servicio.consultar_cuenta("0001")
        self.assertEqual(cuenta_actual.saldo, Decimal("650.00"))
        self.assertEqual(len(movs_actuales), 2)

        # 5. Intento de depósito con importes inválidos -> rechazado sin cambios
        for importe_invalido in ("-50", "0", "0.00", "abc", "10.123", "", "   ", "1,2"):
            with self.assertRaises(ImporteInvalidoError):
                self.servicio.depositar("0001", importe_invalido)

        cuenta_actual, movs_actuales = self.servicio.consultar_cuenta("0001")
        self.assertEqual(cuenta_actual.saldo, Decimal("650.00"))
        self.assertEqual(len(movs_actuales), 2)

        # 6. Reinicio de la aplicación -> los datos persisten en SQLite
        servicio_reiniciado = self._crear_servicio_nuevo()
        cuenta_persistida, movs_persistidos = servicio_reiniciado.consultar_cuenta("0001")
        self.assertEqual(cuenta_persistida.titular, "Ana López")
        self.assertEqual(cuenta_persistida.saldo, Decimal("650.00"))
        self.assertEqual(len(movs_persistidos), 2)
        self.assertEqual(movs_persistidos[0].tipo_operacion, TipoOperacion.DEPOSITO)
        self.assertEqual(movs_persistidos[1].tipo_operacion, TipoOperacion.RETIRO)

        # 7. Retiro exacto de $650.00 -> saldo queda en $0.00
        cuenta_final, mov_final, movs_finales = servicio_reiniciado.retirar("0001", "650.00")
        self.assertEqual(cuenta_final.saldo, Decimal("0.00"))
        self.assertEqual(cuenta_final.saldo_formateado, "$0.00")
        self.assertEqual(mov_final.saldo_resultante, Decimal("0.00"))
        self.assertEqual(len(movs_finales), 3)

    def test_02_numeros_de_cuenta_unicos_y_validacion_titular(self) -> None:
        """Verifica unicidad de números de cuenta y validación de nombre completo."""
        c1 = self.servicio.abrir_cuenta("  Ana   López  ")
        c2 = self.servicio.abrir_cuenta("Carlos Mendoza")
        self.assertEqual(c1.numero_cuenta, "0001")
        self.assertEqual(c1.titular, "Ana López")
        self.assertEqual(c2.numero_cuenta, "0002")
        self.assertNotEqual(c1.numero_cuenta, c2.numero_cuenta)

        for titular_invalido in ("", "   ", "Ana", "A B", "Ana 123", "Ana@Lopez"):
            with self.assertRaises(TitularInvalidoError):
                self.servicio.abrir_cuenta(titular_invalido)

    def test_03_cuenta_inexistente_y_sin_seleccionar(self) -> None:
        """Verifica mensajes claros ante cuentas inexistentes o no seleccionadas."""
        with self.assertRaises(CuentaNoEncontradaError):
            self.servicio.consultar_cuenta("9999")

        with self.assertRaises(CuentaNoEncontradaError):
            self.servicio.depositar("9999", "100.00")

        with self.assertRaises(CuentaNoEncontradaError):
            self.servicio.retirar("9999", "100.00")

        with self.assertRaises(CuentaNoSeleccionadaError):
            self.servicio.depositar(None, "100.00")

        with self.assertRaises(CuentaNoSeleccionadaError):
            self.servicio.retirar("", "100.00")

    def test_04_importes_con_decimales_y_formato_miles(self) -> None:
        """Comprueba exactitud decimal sin errores de punto flotante."""
        self.servicio.abrir_cuenta("María García")
        cuenta, _, _ = self.servicio.depositar("0001", "1,000.10")
        self.assertEqual(cuenta.saldo, Decimal("1000.10"))

        cuenta, _, _ = self.servicio.depositar("0001", "0.20")
        self.assertEqual(cuenta.saldo, Decimal("1000.30"))

        cuenta, _, _ = self.servicio.retirar("0001", "1000.30")
        self.assertEqual(cuenta.saldo, Decimal("0.00"))

    def test_05_atomicidad_transaccion_en_sqlite(self) -> None:
        """Comprueba que un fallo al insertar el movimiento revierte el saldo."""
        self.servicio.abrir_cuenta("Luis Torres")
        self.servicio.depositar("0001", "500.00")

        # Forzamos un error mediante un trigger temporal en la tabla movimientos
        with sqlite3.connect(self.ruta_bd) as conn:
            conn.execute(
                """
                CREATE TRIGGER trg_fallo_prueba
                BEFORE INSERT ON movimientos
                BEGIN
                    SELECT RAISE(ABORT, 'Fallo simulado de inserción');
                END;
                """
            )

        with self.assertRaises(ErrorPersistenciaError):
            self.servicio.retirar("0001", "200.00")

        # El saldo y el historial deben permanecer intactos gracias al ROLLBACK
        cuenta, movs = self.servicio.consultar_cuenta("0001")
        self.assertEqual(cuenta.saldo, Decimal("500.00"))
        self.assertEqual(len(movs), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
