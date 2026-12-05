# Sistema Bancario de Escritorio (Python · Tkinter · SQLite)

Aplicación de escritorio desarrollada en **Python 3** con **Tkinter** y **SQLite** aplicando **Programación Orientada a Objetos (POO)** y separación en capas para el examen práctico final de la asignatura *Programación Orientada a Objetos*.

![Interfaz principal del sistema bancario](docs/evidencias/03_retiro_350.png)

## Funcionalidades principales

- **Apertura de cuentas**: valida que el nombre del titular esté completo (nombre y apellido, solo letras y espacios), asigna automáticamente un número de cuenta único secuencial (`0001`, `0002`, ...) e inicializa el saldo en `$0.00`.
- **Consulta de cuentas**: localiza cualquier cuenta registrada por su número único y muestra su titular, saldo disponible e historial completo de movimientos.
- **Depósitos y retiros**: acepta importes positivos con hasta dos decimales usando aritmética exacta (`Decimal` y centavos enteros en SQLite), valida cuentas inexistentes y fondos disponibles, y permite retirar exactamente el saldo total para dejar la cuenta en `$0.00`.
- **Persistencia transaccional en SQLite**: relaciona las tablas `cuentas` y `movimientos` con llave foránea (`FOREIGN KEY`), actualiza el saldo y registra cada movimiento dentro de una **misma transacción atómica** (`BEGIN IMMEDIATE` / `COMMIT` / `ROLLBACK`), y conserva los datos al reiniciar la aplicación.
- **Interfaz gráfica Tkinter sin dependencias externas**: utiliza únicamente la biblioteca estándar de Python (`tkinter`, `sqlite3`, `decimal`, `unittest`).

## Arquitectura Orientada a Objetos

El proyecto separa estrictamente la interfaz gráfica, las reglas bancarias, los modelos de dominio y el acceso a datos:

```text
main.py
  └── ensambla las dependencias e inicia la ventana
        │
        ▼
VentanaBancaria (src/ui/ventana_principal.py)
  ├── usa componentes personalizados (src/ui/componentes.py, src/ui/estilos.py)
  └── delega operaciones a ──▶ ServicioBancario (src/services/servicio_bancario.py)
                                 ├── valida reglas de negocio (titular, importe, cuenta)
                                 ├── trabaja con modelos Cuenta / Movimiento y excepciones (src/models/)
                                 └── delega persistencia a ──▶ RepositorioBancario (src/database/repositorio_bancario.py)
                                                                 ├── consultas SQL parametrizadas (?)
                                                                 ├── transacciones atómicas (saldo + movimiento)
                                                                 └── usa GestorConexionSQLite (src/database/conexion.py)
                                                                       └── aplica schema.sql sobre data/banco.db
```

### Responsabilidades por clase

| Capa | Clase / Módulo | Responsabilidad principal |
|---|---|---|
| **Modelos** | `Cuenta`, `Movimiento`, `TipoOperacion` | Representan entidades inmutables del dominio y conversión monetaria exacta en centavos/`Decimal`. |
| **Excepciones** | `ErrorBancario` y subclases | Comunican errores de negocio (`TitularInvalidoError`, `ImporteInvalidoError`, `CuentaNoEncontradaError`, `SaldoInsuficienteError`, etc.). |
| **Persistencia** | `GestorConexionSQLite` | Crea y configura conexiones SQLite con `PRAGMA foreign_keys = ON` e inicializa `schema.sql`. |
| **Persistencia** | `RepositorioBancario` | Ejecuta consultas SQL parametrizadas y actualiza saldo + movimiento en una única transacción. |
| **Negocio** | `ServicioBancario` | Encapsula validaciones y casos de uso: abrir cuenta, consultar, depositar y retirar. |
| **Interfaz** | `VentanaBancaria` y widgets en `componentes.py` | Captura datos del usuario, muestra saldo/historial y despliega mensajes claros de confirmación o error. |

## Estructura del proyecto

```text
sistema_bancario/
├── main.py                         # Punto de entrada de la aplicación de escritorio
├── init_db.py                      # Inicialización independiente de la base de datos SQLite
├── README.md                       # Resumen general y arquitectura del proyecto
├── data/                           # Almacena banco.db al ejecutar la aplicación
├── src/
│   ├── models/                     # Entidades Cuenta, Movimiento y excepciones de dominio
│   ├── database/                   # schema.sql, GestorConexionSQLite y RepositorioBancario
│   ├── services/                   # ServicioBancario (reglas de negocio y validaciones)
│   └── ui/                         # estilos.py, componentes.py y VentanaBancaria
├── tests/
│   └── test_sistema_bancario.py    # Pruebas unitarias e integración (casos mínimos + atomicidad)
└── docs/
    ├── GUIA_INSTALACION.md         # Instalación y ejecución desde cero
    ├── MANUAL_USUARIO.md           # Manual de usuario paso a paso
    ├── EVIDENCIA_PRUEBAS.md        # Casos esperados vs obtenidos con capturas
    ├── GUIA_PRESENTACION.md        # Guion breve para explicar la colaboración de clases
    └── evidencias/                 # Capturas de pantalla verificables de cada caso de prueba
```

## Ejecución rápida

No requiere instalar paquetes externos (`pip`), únicamente **Python 3.10 o superior** con Tkinter habilitado.

```bash
# 1. Inicializar la base de datos SQLite (opcional; main.py también la crea si no existe)
python3 init_db.py

# 2. Ejecutar la aplicación de escritorio
python3 main.py

# 3. Ejecutar la suite de pruebas automatizadas
python3 -m unittest discover -s tests -v
```

> En Windows, utiliza `python` o `py` en lugar de `python3`.

## Documentación incluida

- [Guía de instalación y ejecución desde cero](docs/GUIA_INSTALACION.md)
- [Manual de usuario](docs/MANUAL_USUARIO.md)
- [Evidencia de pruebas](docs/EVIDENCIA_PRUEBAS.md)
- [Guía de presentación (colaboración de clases)](docs/GUIA_PRESENTACION.md)
