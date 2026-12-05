"""Repositorio de acceso a datos para cuentas y movimientos en SQLite."""

from decimal import Decimal
import sqlite3

from src.database.conexion import GestorConexionSQLite
from src.models.cuenta import Cuenta, centavos_a_decimal, decimal_a_centavos
from src.models.excepciones import (
    CuentaNoEncontradaError,
    ErrorPersistenciaError,
    SaldoInsuficienteError,
)
from src.models.movimiento import Movimiento, TipoOperacion


class RepositorioBancario:
    """Encapsula todas las consultas SQL parametrizadas y transacciones atómicas.

    Ninguna otra capa accede directamente a SQLite. Cada operación que modifica
    saldo e historial se ejecuta dentro de una misma transacción SQLite para
    preservar la consistencia ante errores o rechazos.
    """

    def __init__(self, gestor_conexion: GestorConexionSQLite) -> None:
        self._gestor_conexion = gestor_conexion
        self._gestor_conexion.inicializar_esquema()

    def crear_cuenta(self, titular: str, fecha_apertura: str) -> Cuenta:
        """Crea una cuenta nueva con número único secuencial y saldo inicial $0.00."""
        conexion = self._gestor_conexion.obtener_conexion()
        try:
            conexion.execute("BEGIN IMMEDIATE;")
            fila_max = conexion.execute(
                "SELECT COALESCE(MAX(CAST(numero_cuenta AS INTEGER)), 0) AS max_num "
                "FROM cuentas;"
            ).fetchone()
            siguiente_numero = int(fila_max["max_num"]) + 1
            numero_cuenta = f"{siguiente_numero:04d}"

            cursor = conexion.execute(
                """
                INSERT INTO cuentas (numero_cuenta, titular, saldo_centavos, fecha_apertura)
                VALUES (?, ?, ?, ?);
                """,
                (numero_cuenta, titular, 0, fecha_apertura),
            )
            cuenta_id = int(cursor.lastrowid)
            conexion.execute("COMMIT;")
            return Cuenta(
                id=cuenta_id,
                numero_cuenta=numero_cuenta,
                titular=titular,
                saldo=Decimal("0.00"),
                fecha_apertura=fecha_apertura,
            )
        except sqlite3.Error as exc:
            self._hacer_rollback_seguro(conexion)
            raise ErrorPersistenciaError(
                f"Error al guardar la nueva cuenta en la base de datos: {exc}"
            ) from exc
        finally:
            conexion.close()

    def obtener_cuenta_por_numero(self, numero_cuenta: str) -> Cuenta | None:
        """Busca una cuenta por su número único. Devuelve None si no existe."""
        conexion = self._gestor_conexion.obtener_conexion()
        try:
            fila = conexion.execute(
                """
                SELECT id, numero_cuenta, titular, saldo_centavos, fecha_apertura
                FROM cuentas
                WHERE numero_cuenta = ?;
                """,
                (numero_cuenta,),
            ).fetchone()
            if fila is None:
                return None
            return self._fila_a_cuenta(fila)
        except sqlite3.Error as exc:
            raise ErrorPersistenciaError(
                f"Error al consultar la cuenta '{numero_cuenta}': {exc}"
            ) from exc
        finally:
            conexion.close()

    def listar_cuentas(self) -> list[Cuenta]:
        """Devuelve todas las cuentas registradas ordenadas por número de cuenta."""
        conexion = self._gestor_conexion.obtener_conexion()
        try:
            filas = conexion.execute(
                """
                SELECT id, numero_cuenta, titular, saldo_centavos, fecha_apertura
                FROM cuentas
                ORDER BY CAST(numero_cuenta AS INTEGER) ASC;
                """
            ).fetchall()
            return [self._fila_a_cuenta(fila) for fila in filas]
        except sqlite3.Error as exc:
            raise ErrorPersistenciaError(
                f"Error al listar las cuentas registradas: {exc}"
            ) from exc
        finally:
            conexion.close()

    def obtener_movimientos(self, cuenta_id: int) -> list[Movimiento]:
        """Recupera el historial de movimientos de una cuenta en orden cronológico."""
        conexion = self._gestor_conexion.obtener_conexion()
        try:
            filas = conexion.execute(
                """
                SELECT id, cuenta_id, tipo_operacion, importe_centavos,
                       saldo_resultante_centavos, fecha_hora
                FROM movimientos
                WHERE cuenta_id = ?
                ORDER BY id ASC;
                """,
                (cuenta_id,),
            ).fetchall()
            return [self._fila_a_movimiento(fila) for fila in filas]
        except sqlite3.Error as exc:
            raise ErrorPersistenciaError(
                f"Error al consultar el historial de movimientos: {exc}"
            ) from exc
        finally:
            conexion.close()

    def registrar_operacion(
        self,
        numero_cuenta: str,
        tipo_operacion: TipoOperacion,
        importe: Decimal,
        fecha_hora: str,
    ) -> tuple[Cuenta, Movimiento]:
        """Actualiza el saldo y registra el movimiento en una misma transacción.

        Si la cuenta no existe, el saldo es insuficiente o ocurre cualquier error
        durante la escritura, se ejecuta ROLLBACK dejando intactos el saldo y
        el historial de movimientos.
        """
        importe_centavos = decimal_a_centavos(importe)
        conexion = self._gestor_conexion.obtener_conexion()
        try:
            conexion.execute("BEGIN IMMEDIATE;")

            fila_cuenta = conexion.execute(
                """
                SELECT id, numero_cuenta, titular, saldo_centavos, fecha_apertura
                FROM cuentas
                WHERE numero_cuenta = ?;
                """,
                (numero_cuenta,),
            ).fetchone()

            if fila_cuenta is None:
                self._hacer_rollback_seguro(conexion)
                raise CuentaNoEncontradaError(
                    f"La cuenta '{numero_cuenta}' no existe."
                )

            saldo_actual_centavos = int(fila_cuenta["saldo_centavos"])

            if tipo_operacion == TipoOperacion.DEPOSITO:
                nuevo_saldo_centavos = saldo_actual_centavos + importe_centavos
            else:
                if importe_centavos > saldo_actual_centavos:
                    self._hacer_rollback_seguro(conexion)
                    saldo_actual_dec = centavos_a_decimal(saldo_actual_centavos)
                    raise SaldoInsuficienteError(
                        f"Saldo insuficiente: disponible ${saldo_actual_dec:,.2f}, "
                        f"intentaste retirar ${importe:,.2f}."
                    )
                nuevo_saldo_centavos = saldo_actual_centavos - importe_centavos

            conexion.execute(
                """
                UPDATE cuentas
                SET saldo_centavos = ?
                WHERE id = ?;
                """,
                (nuevo_saldo_centavos, fila_cuenta["id"]),
            )

            cursor_mov = conexion.execute(
                """
                INSERT INTO movimientos (
                    cuenta_id,
                    tipo_operacion,
                    importe_centavos,
                    saldo_resultante_centavos,
                    fecha_hora
                )
                VALUES (?, ?, ?, ?, ?);
                """,
                (
                    fila_cuenta["id"],
                    tipo_operacion.value,
                    importe_centavos,
                    nuevo_saldo_centavos,
                    fecha_hora,
                ),
            )
            movimiento_id = int(cursor_mov.lastrowid)
            conexion.execute("COMMIT;")

            cuenta_actualizada = Cuenta(
                id=int(fila_cuenta["id"]),
                numero_cuenta=str(fila_cuenta["numero_cuenta"]),
                titular=str(fila_cuenta["titular"]),
                saldo=centavos_a_decimal(nuevo_saldo_centavos),
                fecha_apertura=str(fila_cuenta["fecha_apertura"]),
            )
            movimiento = Movimiento(
                id=movimiento_id,
                cuenta_id=cuenta_actualizada.id,
                tipo_operacion=tipo_operacion,
                importe=centavos_a_decimal(importe_centavos),
                saldo_resultante=centavos_a_decimal(nuevo_saldo_centavos),
                fecha_hora=fecha_hora,
            )
            return cuenta_actualizada, movimiento

        except (CuentaNoEncontradaError, SaldoInsuficienteError):
            raise
        except sqlite3.Error as exc:
            self._hacer_rollback_seguro(conexion)
            raise ErrorPersistenciaError(
                f"Error al registrar la operación en SQLite: {exc}"
            ) from exc
        finally:
            conexion.close()

    @staticmethod
    def _hacer_rollback_seguro(conexion: sqlite3.Connection) -> None:
        """Revierte la transacción activa sin propagar errores secundarios."""
        try:
            if conexion.in_transaction:
                conexion.execute("ROLLBACK;")
        except sqlite3.Error:
            pass

    @staticmethod
    def _fila_a_cuenta(fila: sqlite3.Row) -> Cuenta:
        return Cuenta(
            id=int(fila["id"]),
            numero_cuenta=str(fila["numero_cuenta"]),
            titular=str(fila["titular"]),
            saldo=centavos_a_decimal(int(fila["saldo_centavos"])),
            fecha_apertura=str(fila["fecha_apertura"]),
        )

    @staticmethod
    def _fila_a_movimiento(fila: sqlite3.Row) -> Movimiento:
        return Movimiento(
            id=int(fila["id"]),
            cuenta_id=int(fila["cuenta_id"]),
            tipo_operacion=TipoOperacion(str(fila["tipo_operacion"])),
            importe=centavos_a_decimal(int(fila["importe_centavos"])),
            saldo_resultante=centavos_a_decimal(int(fila["saldo_resultante_centavos"])),
            fecha_hora=str(fila["fecha_hora"]),
        )
