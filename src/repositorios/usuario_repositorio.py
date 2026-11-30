"""Acceso a datos de la tabla usuarios."""

from repositorios.database import conexion


def guardar(usuario, referencia=None):
    with conexion() as con:
        con.execute(
            "INSERT INTO usuarios (nombre_usuario, sal, contrasena_hash, rol, referencia) "
            "VALUES (?, ?, ?, ?, ?)",
            (usuario.nombre_usuario, usuario.sal, usuario.contrasena_hash,
             usuario.rol, referencia),
        )


def buscar(nombre_usuario):
    with conexion() as con:
        fila = con.execute(
            "SELECT * FROM usuarios WHERE nombre_usuario = ?", (nombre_usuario,)
        ).fetchone()
    return dict(fila) if fila else None


def contar():
    with conexion() as con:
        return con.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]


def eliminar_por_referencia(referencia, rol):
    with conexion() as con:
        con.execute(
            "DELETE FROM usuarios WHERE referencia = ? AND rol = ?", (referencia, rol)
        )
