"""Conexión y esquema de la base de datos SQLite del SGE."""

import os
import sqlite3
from contextlib import contextmanager

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_usuario TEXT NOT NULL UNIQUE,
    sal BLOB NOT NULL,
    contrasena_hash BLOB NOT NULL,
    rol TEXT NOT NULL,
    referencia TEXT
);
CREATE TABLE IF NOT EXISTS estudiantes (
    documento TEXT PRIMARY KEY,
    nombres TEXT NOT NULL,
    apellidos TEXT NOT NULL,
    correo TEXT
);
CREATE TABLE IF NOT EXISTS docentes (
    documento TEXT PRIMARY KEY,
    nombres TEXT NOT NULL,
    apellidos TEXT NOT NULL,
    correo TEXT
);
CREATE TABLE IF NOT EXISTS cursos (
    codigo TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    creditos INTEGER NOT NULL,
    activo INTEGER NOT NULL DEFAULT 1,
    docente_documento TEXT REFERENCES docentes(documento) ON DELETE SET NULL
);
CREATE TABLE IF NOT EXISTS matriculas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    estudiante_documento TEXT NOT NULL
        REFERENCES estudiantes(documento) ON DELETE CASCADE,
    curso_codigo TEXT NOT NULL REFERENCES cursos(codigo) ON DELETE CASCADE,
    fecha TEXT NOT NULL,
    nota REAL,
    UNIQUE (estudiante_documento, curso_codigo)
);
"""


def ruta_bd():
    """Ruta del archivo de base de datos (se puede cambiar con SGE_DB)."""
    return os.environ.get("SGE_DB", os.path.join(RAIZ, "sge.db"))


@contextmanager
def conexion():
    """Abre una conexión, confirma los cambios y la cierra al terminar."""
    con = sqlite3.connect(ruta_bd())
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def inicializar_bd():
    """Crea las tablas si todavía no existen."""
    with conexion() as con:
        con.executescript(ESQUEMA)
