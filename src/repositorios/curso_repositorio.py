"""Acceso a datos de la tabla cursos."""

from repositorios.database import conexion

CONSULTA_BASE = (
    "SELECT c.*, d.nombres || ' ' || d.apellidos AS docente_nombre "
    "FROM cursos c LEFT JOIN docentes d ON d.documento = c.docente_documento"
)


def guardar(codigo, nombre, creditos, docente_documento):
    with conexion() as con:
        con.execute(
            "INSERT INTO cursos (codigo, nombre, creditos, docente_documento) "
            "VALUES (?, ?, ?, ?)",
            (codigo, nombre, creditos, docente_documento),
        )


def buscar(codigo):
    with conexion() as con:
        fila = con.execute(CONSULTA_BASE + " WHERE c.codigo = ?", (codigo,)).fetchone()
    return dict(fila) if fila else None


def listar(docente_documento=None):
    consulta = CONSULTA_BASE
    parametros = ()
    if docente_documento:
        consulta += " WHERE c.docente_documento = ?"
        parametros = (docente_documento,)
    with conexion() as con:
        filas = con.execute(consulta + " ORDER BY c.codigo", parametros).fetchall()
    return [dict(f) for f in filas]


def cambiar_estado(codigo, activo):
    with conexion() as con:
        con.execute(
            "UPDATE cursos SET activo = ? WHERE codigo = ?", (1 if activo else 0, codigo)
        )
