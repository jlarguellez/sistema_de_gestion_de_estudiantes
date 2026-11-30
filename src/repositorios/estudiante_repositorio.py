"""Acceso a datos de la tabla estudiantes."""

from repositorios.database import conexion


def guardar(documento, nombres, apellidos, correo):
    with conexion() as con:
        con.execute(
            "INSERT INTO estudiantes (documento, nombres, apellidos, correo) "
            "VALUES (?, ?, ?, ?)",
            (documento, nombres, apellidos, correo),
        )


def actualizar(documento, nombres, apellidos, correo):
    with conexion() as con:
        con.execute(
            "UPDATE estudiantes SET nombres = ?, apellidos = ?, correo = ? "
            "WHERE documento = ?",
            (nombres, apellidos, correo, documento),
        )


def eliminar(documento):
    with conexion() as con:
        con.execute("DELETE FROM estudiantes WHERE documento = ?", (documento,))


def buscar_por_documento(documento):
    with conexion() as con:
        fila = con.execute(
            "SELECT * FROM estudiantes WHERE documento = ?", (documento,)
        ).fetchone()
    return dict(fila) if fila else None


def listar(texto=""):
    patron = f"%{texto}%"
    with conexion() as con:
        filas = con.execute(
            "SELECT * FROM estudiantes "
            "WHERE documento LIKE ? OR nombres LIKE ? OR apellidos LIKE ? "
            "ORDER BY apellidos, nombres",
            (patron, patron, patron),
        ).fetchall()
    return [dict(f) for f in filas]
