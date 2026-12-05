# Guía de Presentación · Colaboración de Clases

Usa este resumen rápido durante tu exposición en clase para demostrar el flujo bancario y explicar claramente cómo colaboran las clases del sistema (criterio **Presentación · 5 puntos** de la rúbrica).

## 1. Cómo explicar la arquitectura en 60 segundos

El proyecto está organizado en **cuatro capas con responsabilidades separadas**:

1. **Capa de Interfaz (`VentanaBancaria` en `src/ui/ventana_principal.py`)**:
   - Dibuja los formularios, botones, saldo e historial usando los componentes reutilizables de `src/ui/componentes.py` (`TarjetaRedondeada`, `EntradaRedondeada`, `BotonRedondeado` y `TablaMovimientos`).
   - **No contiene reglas bancarias ni SQL**: solo captura el texto del usuario, llama a un método de `ServicioBancario` y muestra el resultado o el mensaje de error en la barra inferior.

2. **Capa de Reglas Bancarias (`ServicioBancario` en `src/services/servicio_bancario.py`)**:
   - Encapsula toda la lógica de negocio: valida que el titular esté completo, que el importe sea positivo con máximo dos decimales y que exista una cuenta seleccionada.
   - Si algo no cumple las reglas, lanza una excepción específica del dominio (`TitularInvalidoError`, `ImporteInvalidoError`, `SaldoInsuficienteError`, `CuentaNoEncontradaError`).

3. **Capa de Persistencia (`GestorConexionSQLite` y `RepositorioBancario` en `src/database/`)**:
   - `GestorConexionSQLite` abre las conexiones activando `PRAGMA foreign_keys = ON` e inicializa el esquema `schema.sql`.
   - `RepositorioBancario` ejecuta únicamente **consultas parametrizadas (`?`)** y encapsula el `UPDATE cuentas` junto con el `INSERT INTO movimientos` dentro de **una misma transacción** (`BEGIN IMMEDIATE` / `COMMIT` / `ROLLBACK`). Si ocurre un error o el saldo es insuficiente, revierte todo sin alterar la base de datos.

4. **Capa de Modelos (`Cuenta`, `Movimiento`, `TipoOperacion` y excepciones en `src/models/`)**:
   - Son las estructuras de datos que viajan entre las capas. Usan `Decimal` en Python y centavos enteros en SQLite para evitar errores de redondeo de punto flotante (`float`).

## 2. Ejemplo de recorrido paso a paso (al presionar "Retirar")

1. El usuario escribe `350.00` y hace clic en **Retirar**.
2. `VentanaBancaria.manejar_retirar()` invoca `ServicioBancario.retirar("0001", "350.00")`.
3. `ServicioBancario` valida que haya cuenta seleccionada y que `"350.00"` sea un `Decimal` positivo con hasta dos decimales.
4. `ServicioBancario` llama a `RepositorioBancario.registrar_operacion(...)`.
5. `RepositorioBancario` inicia una transacción SQLite, verifica que la cuenta exista y tenga saldo suficiente (`$1,000.00 >= $350.00`), actualiza el saldo a `$650.00`, inserta el registro en `movimientos` y hace `COMMIT`.
6. Devuelve los objetos `Cuenta` y `Movimiento` actualizados hasta `VentanaBancaria`, que refresca el saldo (`$650.00`), agrega la fila en `TablaMovimientos` y muestra `Última operación: retiro registrado correctamente.`

## 3. Guion rápido para la demostración en vivo

1. Ejecuta `python main.py`.
2. Crea la cuenta para `Ana López` -> muestra número `0001` y saldo `$0.00`.
3. Deposita `1000.00` -> muestra saldo `$1,000.00` y el primer movimiento.
4. Retira `350.00` -> muestra saldo `$650.00` y el segundo movimiento.
5. Intenta retirar `700.00` -> muestra el error rojo de saldo insuficiente y confirma que el saldo sigue en `$650.00`.
6. Intenta depositar `-150` -> muestra el error rojo de importe inválido y confirma que el historial no cambió.
7. Cierra la ventana y vuelve a abrir `python main.py`; busca `0001` -> demuestra la persistencia en SQLite.
8. Retira exactamente `650.00` -> muestra el saldo final en `$0.00`.
9. *(Opcional)* Ejecuta `python -m unittest discover -s tests -v` para mostrar las 5 pruebas automatizadas en verde.
