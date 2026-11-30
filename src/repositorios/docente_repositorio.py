"""Acceso a datos de la tabla docentes."""

from repositorios.database import conexion


def guardar(documento, nombres, apellidos, correo):
    with conexion() as con:
        con.execute(
            "INSERT INTO docentes (documento, nombres, apellidos, correo) "
            "VALUES (?, ?, ?, ?)",
            (documento, nombres, apellidos, correo),
        )


def buscar_por_documento(documento):
    with conexion() as con:
        fila = con.execute(
            "SELECT * FROM docentes WHERE documento = ?", (documento,)
        ).fetchone()
    return dict(fila) if fila else None


def listar():
    with conexion() as con:
        filas = con.execute(
            "SELECT * FROM docentes ORDER BY apellidos, nombres"
        ).fetchall()
    return [dict(f) for f in filas]
