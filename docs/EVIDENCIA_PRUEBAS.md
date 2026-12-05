# Evidencia de Pruebas · Sistema Bancario

Este documento registra la ejecución y verificación de todos los casos de prueba mínimos requeridos por el examen práctico, tanto en la interfaz gráfica Tkinter como mediante pruebas automatizadas (`unittest`).

## 1. Matriz de resultados (Pruebas mínimas)

| # | Caso de prueba | Datos de entrada | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|
| **CP-01** | Apertura de cuenta | Titular: `Ana López` | Se genera número único `0001`, se muestra `Titular: Ana López`, saldo inicial `$0.00` e historial vacío. | Cuenta `0001` creada correctamente con saldo `$0.00` y 0 movimientos. | **APROBADO** |
| **CP-02** | Depósito válido | Cuenta: `0001`, Importe: `1000.00` | Saldo actualizado a `$1,000.00`, 1 movimiento (`Depósito`, `$1,000.00`, saldo `$1,000.00`). | Saldo `$1,000.00` y registro de depósito visible en la tabla y en SQLite. | **APROBADO** |
| **CP-03** | Retiro válido | Cuenta: `0001`, Importe: `350.00` | Saldo actualizado a `$650.00`, 2 movimientos (`Retiro`, `$350.00`, saldo `$650.00`). | Saldo `$650.00` y 2 movimientos registrados con fecha y hora. | **APROBADO** |
| **CP-04** | Retiro con saldo insuficiente | Cuenta: `0001`, Importe: `700.00` | Operación rechazada con mensaje claro; saldo permanece en `$650.00` y siguen existiendo solo 2 movimientos. | Mensaje `Error: Saldo insuficiente: disponible $650.00, intentaste retirar $700.00.` Saldo `$650.00` e historial intactos. | **APROBADO** |
| **CP-05** | Depósito con importe inválido | Cuenta: `0001`, Importe: `-150` (y también `0`, `abc`, `10.123`, vacío) | Operación rechazada con mensaje claro; saldo permanece en `$650.00` y el historial no cambia. | Mensaje `Error: El importe debe ser un número positivo mayor a $0.00.` Saldo `$650.00` e historial intactos (2 movimientos). | **APROBADO** |
| **CP-06** | Persistencia tras reiniciar la aplicación | Cerrar ventana, reabrir aplicación sobre el mismo archivo SQLite y buscar `0001` | Se recuperan `Titular: Ana López`, saldo `$650.00` y los 2 movimientos previos. | Al consultar `0001` tras el reinicio se muestran `$650.00` y los 2 movimientos intactos. | **APROBADO** |
| **CP-07** | Retiro total por el saldo disponible | Cuenta: `0001`, Importe: `650.00` | Saldo queda exactamente en `$0.00`, se registra el tercer movimiento (`Retiro`, `$650.00`, saldo `$0.00`). | Saldo `$0.00` y 3 movimientos persistidos correctamente. | **APROBADO** |
| **CP-08** | Cuenta inexistente / titular incompleto / atomicidad | Cuenta `9999`, titular `Ana`, fallo simulado en `INSERT movimientos` | Mensajes claros de rechazo; ante fallo SQLite, `ROLLBACK` deja el saldo intacto. | Verificado en pruebas automatizadas (`test_02`, `test_03` y `test_05`). | **APROBADO** |

---

## 2. Evidencia visual de la interfaz gráfica

### CP-01 · Apertura de cuenta (`$0.00`)
![CP-01 Apertura de cuenta](evidencias/01_apertura_cuenta.png)

### CP-02 · Depósito de `$1,000.00`
![CP-02 Depósito de 1000](evidencias/02_deposito_1000.png)

### CP-03 · Retiro de `$350.00` (saldo `$650.00`)
![CP-03 Retiro de 350](evidencias/03_retiro_350.png)

### CP-04 · Intento de retiro de `$700.00` (rechazado por saldo insuficiente)
![CP-04 Retiro 700 rechazado](evidencias/04_retiro_700_rechazado.png)

### CP-05 · Intento de depósito con importe inválido (`-150`)
![CP-05 Importe inválido rechazado](evidencias/05_importe_invalido.png)

### CP-06 · Reinicio de la aplicación y comprobación de persistencia
![CP-06 Persistencia tras reinicio](evidencias/06_persistencia_reinicio.png)

### CP-07 · Retiro exacto de `$650.00` (saldo final `$0.00`)
![CP-07 Retiro total dejando saldo en cero](evidencias/07_retiro_total_cero.png)

---

## 3. Evidencia de pruebas automatizadas (`unittest`)

Comando ejecutado:
```bash
python3 -m unittest discover -s tests -v
```

Salida verificada:
```text
test_01_flujo_minimo_completo_y_persistencia_tras_reinicio (test_sistema_bancario.TestSistemaBancario.test_01_flujo_minimo_completo_y_persistencia_tras_reinicio)
Ejecuta el flujo completo de pruebas mínimas del examen paso a paso. ... ok
test_02_numeros_de_cuenta_unicos_y_validacion_titular (test_sistema_bancario.TestSistemaBancario.test_02_numeros_de_cuenta_unicos_y_validacion_titular)
Verifica unicidad de números de cuenta y validación de nombre completo. ... ok
test_03_cuenta_inexistente_y_sin_seleccionar (test_sistema_bancario.TestSistemaBancario.test_03_cuenta_inexistente_y_sin_seleccionar)
Verifica mensajes claros ante cuentas inexistentes o no seleccionadas. ... ok
test_04_importes_con_decimales_y_formato_miles (test_sistema_bancario.TestSistemaBancario.test_04_importes_con_decimales_y_formato_miles)
Comprueba exactitud decimal sin errores de punto flotante. ... ok
test_05_atomicidad_transaccion_en_sqlite (test_sistema_bancario.TestSistemaBancario.test_05_atomicidad_transaccion_en_sqlite)
Comprueba que un fallo al insertar el movimiento revierte el saldo. ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.298s

OK
```
