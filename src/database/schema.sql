PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS cuentas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_cuenta TEXT NOT NULL UNIQUE,
    titular TEXT NOT NULL CHECK (length(trim(titular)) > 0),
    saldo_centavos INTEGER NOT NULL DEFAULT 0 CHECK (saldo_centavos >= 0),
    fecha_apertura TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS movimientos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cuenta_id INTEGER NOT NULL,
    tipo_operacion TEXT NOT NULL CHECK (tipo_operacion IN ('Depósito', 'Retiro')),
    importe_centavos INTEGER NOT NULL CHECK (importe_centavos > 0),
    saldo_resultante_centavos INTEGER NOT NULL CHECK (saldo_resultante_centavos >= 0),
    fecha_hora TEXT NOT NULL,
    FOREIGN KEY (cuenta_id) REFERENCES cuentas(id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_movimientos_cuenta_id
    ON movimientos (cuenta_id, id);
