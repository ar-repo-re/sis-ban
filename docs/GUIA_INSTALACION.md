# Guía de Instalación y Ejecución desde Cero

Esta guía explica cómo preparar el entorno, inicializar la base de datos SQLite, ejecutar la aplicación de escritorio y correr las pruebas automatizadas en un equipo nuevo.

## 1. Requisitos previos

- **Python 3.10 o superior** (recomendado Python 3.11 o 3.12).
- **Tkinter** (incluido por defecto en los instaladores oficiales de Python para Windows y macOS).
- **SQLite3** (incluido en la biblioteca estándar de Python).
- **Git** (opcional, para clonar el repositorio).

> Esta aplicación **no requiere dependencias externas de terceros (`pip install`)**, lo que garantiza una ejecución limpia y reproducible en cualquier sistema.

### Verificar Python y Tkinter

Ejecuta en una terminal (CMD, PowerShell o Bash):

- **Windows:**
  ```powershell
  python --version
  python -m tkinter
  ```
- **Linux / macOS:**
  ```bash
  python3 --version
  python3 -m tkinter
  ```

Si `python -m tkinter` abre una pequeña ventana de prueba, Tkinter está listo.

> **Nota para Ubuntu/Debian Linux:** si Tkinter no está instalado, instálalo con:
> ```bash
> sudo apt-get update && sudo apt-get install -y python3-tk
> ```

## 2. Obtener el código fuente

Clona el repositorio y entra en la carpeta del proyecto:

```bash
git clone <URL_DEL_REPOSITORIO>
cd sistema_bancario
```

*(Si descargaste el proyecto como archivo `.zip`, descomprímelo y abre la terminal dentro de la carpeta `sistema_bancario`.)*

## 3. Inicializar la base de datos SQLite

La aplicación crea automáticamente la base de datos al iniciar, pero también incluye un script dedicado para inicializar el esquema relacional (`src/database/schema.sql`) desde cero:

- **Windows:**
  ```powershell
  python init_db.py
  ```
- **Linux / macOS:**
  ```bash
  python3 init_db.py
  ```

Salida esperada:
```text
Base de datos SQLite inicializada correctamente en: .../sistema_bancario/data/banco.db
```

Esto crea el archivo `data/banco.db` con las tablas:
- `cuentas`: almacena `id`, `numero_cuenta` (único), `titular`, `saldo_centavos` y `fecha_apertura`.
- `movimientos`: almacena `id`, `cuenta_id` (llave foránea a `cuentas.id`), `tipo_operacion`, `importe_centavos`, `saldo_resultante_centavos` y `fecha_hora`.

## 4. Ejecutar la aplicación de escritorio

- **Windows:**
  ```powershell
  python main.py
  ```
- **Linux / macOS:**
  ```bash
  python3 main.py
  ```

Se abrirá la ventana **Sistema bancario** con el panel de **Operaciones bancarias**.

*(Opcionalmente, puedes indicar una ruta personalizada para el archivo SQLite pasando el argumento en línea de comandos: `python main.py ruta/mi_banco.db`.)*

## 5. Ejecutar las pruebas automatizadas

Para comprobar todas las validaciones, el flujo mínimo del examen, la persistencia y la atomicidad de las transacciones:

- **Windows:**
  ```powershell
  python -m unittest discover -s tests -v
  ```
- **Linux / macOS:**
  ```bash
  python3 -m unittest discover -s tests -v
  ```

Todos los casos deben finalizar con `OK`.

## 6. Reiniciar los datos de demostración (opcional)

Si deseas comenzar con una base de datos completamente vacía antes de una demostración:

1. Cierra la aplicación.
2. Elimina el archivo `data/banco.db`.
3. Ejecuta nuevamente `python init_db.py` (o inicia directamente `python main.py`).
