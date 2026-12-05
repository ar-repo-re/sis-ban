# Manual de Usuario · Sistema Bancario

Este manual describe paso a paso cómo utilizar la aplicación de escritorio **Sistema bancario** para abrir cuentas ficticias, consultar saldos, registrar depósitos y retiros, y revisar el historial de movimientos.

## 1. Pantalla principal

Al abrir la aplicación verás la ventana **Operaciones bancarias**, organizada en cuatro áreas claras:

1. **Abrir cuenta**: formulario para registrar nuevos titulares.
2. **Consultar cuenta**: buscador por número de cuenta y visualización del titular activo.
3. **Saldo y operaciones**: indicador del **Saldo disponible**, campo **Importe (MXN)** y botones **Depositar** y **Retirar**.
4. **Historial de movimientos**: tabla cronológica con fecha y hora, tipo de operación, importe y saldo resultante.
5. **Barra inferior de estado**: muestra mensajes en color verde cuando una operación se completa con éxito y en color rojo cuando una regla de validación rechaza la acción.

---

## 2. Abrir una cuenta nueva

1. En la tarjeta **Abrir cuenta**, escribe el nombre completo del cliente en el campo **Nombre del titular** (por ejemplo, `Ana López`).
2. Haz clic en el botón **Crear cuenta** (o presiona la tecla `Enter`).
3. El sistema:
   - Valida que el nombre esté completo (nombre y apellido, únicamente letras y espacios).
   - Genera automáticamente un número de cuenta único (por ejemplo, `0001`).
   - Inicializa el saldo en **`$0.00`**.
   - Selecciona automáticamente la nueva cuenta en el panel derecho y muestra el mensaje de confirmación en la barra inferior.

![Apertura de cuenta](evidencias/01_apertura_cuenta.png)

---

## 3. Consultar una cuenta existente

1. En la tarjeta **Consultar cuenta**, escribe el número de cuenta (por ejemplo, `0001`) en el campo **Número de cuenta**.
2. Haz clic en **Buscar** (o presiona `Enter`).
3. Si la cuenta existe, se muestran el nombre del titular (`Titular: Ana López`), su **Saldo disponible** actual y su **Historial de movimientos**.
4. Si la cuenta no existe, el sistema limpia los datos en pantalla y muestra un mensaje de error claro (`Error: La cuenta '9999' no existe.`).

---

## 4. Realizar un depósito

1. Asegúrate de tener una cuenta cargada en **Consultar cuenta**.
2. En el campo **Importe (MXN)** ingresa una cantidad positiva con hasta dos decimales (por ejemplo, `1000.00` o `1000`).
3. Haz clic en el botón azul **Depositar**.
4. El saldo disponible se actualiza inmediatamente, se agrega una fila de tipo `Depósito` al historial y la barra inferior muestra:
   `Última operación: depósito registrado correctamente.`

![Depósito registrado](evidencias/02_deposito_1000.png)

---

## 5. Realizar un retiro

1. Con la cuenta seleccionada, ingresa en **Importe (MXN)** el monto a retirar (por ejemplo, `350.00`).
2. Haz clic en el botón **Retirar**.
3. Si el importe es válido y no supera el saldo disponible:
   - Se descuenta del saldo disponible (si retiras exactamente el total disponible, el saldo queda en `$0.00`).
   - Se agrega una fila de tipo `Retiro` al historial.
   - La barra inferior muestra: `Última operación: retiro registrado correctamente.`

![Retiro registrado](evidencias/03_retiro_350.png)

---

## 6. Validaciones y mensajes de error comunes

El sistema protege la integridad de los datos rechazando operaciones inválidas **sin modificar el saldo ni el historial**:

| Situación | Mensaje mostrado en la barra inferior | Efecto en saldo e historial |
|---|---|---|
| Nombre vacío o incompleto (ej. `Ana`) | `Error: El nombre del titular debe estar completo (nombre y apellido).` | No se crea ninguna cuenta. |
| Número de cuenta inexistente (ej. `9999`) | `Error: La cuenta '9999' no existe.` | No se altera ningún registro. |
| Importe negativo, cero o texto (ej. `-150`, `0`, `abc`) | `Error: El importe debe ser un número positivo mayor a $0.00.` / `Importe inválido...` | Saldo e historial permanecen intactos. |
| Más de dos decimales (ej. `25.125`) | `Error: El importe solo puede tener hasta dos decimales.` | Saldo e historial permanecen intactos. |
| Retiro mayor al saldo disponible (ej. retirar `$700.00` con saldo `$650.00`) | `Error: Saldo insuficiente: disponible $650.00, intentaste retirar $700.00.` | Saldo e historial permanecen intactos. |

![Ejemplo de operación rechazada por saldo insuficiente](evidencias/04_retiro_700_rechazado.png)

---

## 7. Persistencia al reiniciar

Toda cuenta creada y todo movimiento válido se guardan de forma inmediata en la base de datos SQLite (`data/banco.db`). Al cerrar la ventana y volver a ejecutar la aplicación, basta con ingresar el número de cuenta en **Consultar cuenta** y presionar **Buscar** para recuperar exactamente el mismo saldo e historial de movimientos.
