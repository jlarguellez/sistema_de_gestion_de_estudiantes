"""Acceso a datos de la tabla matriculas."""

from datetime import date

from repositorios.database import conexion


def guardar(estudiante_documento, curso_codigo):
    with conexion() as con:
        con.execute(
            "INSERT INTO matriculas (estudiante_documento, curso_codigo, fecha) "
            "VALUES (?, ?, ?)",
            (estudiante_documento, curso_codigo, date.today().isoformat()),
        )


def existe(estudiante_documento, curso_codigo):
    with conexion() as con:
        fila = con.execute(
            "SELECT 1 FROM matriculas WHERE estudiante_documento = ? AND curso_codigo = ?",
            (estudiante_documento, curso_codigo),
        ).fetchone()
    return fila is not None


def buscar(matricula_id):
    with conexion() as con:
        fila = con.execute(
            "SELECT m.*, c.docente_documento FROM matriculas m "
            "JOIN cursos c ON c.codigo = m.curso_codigo WHERE m.id = ?",
            (matricula_id,),
        ).fetchone()
    return dict(fila) if fila else None


def listar():
    with conexion() as con:
        filas = con.execute(
            "SELECT m.id, m.fecha, m.nota, m.estudiante_documento, m.curso_codigo, "
            "e.nombres || ' ' || e.apellidos AS estudiante_nombre, c.nombre AS curso_nombre "
            "FROM matriculas m "
            "JOIN estudiantes e ON e.documento = m.estudiante_documento "
            "JOIN cursos c ON c.codigo = m.curso_codigo "
            "ORDER BY m.id DESC"
        ).fetchall()
    return [dict(f) for f in filas]


def listar_por_estudiante(documento):
    with conexion() as con:
        filas = con.execute(
            "SELECT m.id, m.nota, m.curso_codigo, c.nombre AS curso_nombre, c.creditos "
            "FROM matriculas m JOIN cursos c ON c.codigo = m.curso_codigo "
            "WHERE m.estudiante_documento = ? ORDER BY c.codigo",
            (documento,),
        ).fetchall()
    return [dict(f) for f in filas]


def listar_por_curso(codigo):
    with conexion() as con:
        filas = con.execute(
            "SELECT m.id, m.nota, m.estudiante_documento, "
            "e.nombres || ' ' || e.apellidos AS estudiante_nombre "
            "FROM matriculas m JOIN estudiantes e ON e.documento = m.estudiante_documento "
            "WHERE m.curso_codigo = ? ORDER BY e.apellidos, e.nombres",
            (codigo,),
        ).fetchall()
    return [dict(f) for f in filas]


def actualizar_nota(matricula_id, nota):
    with conexion() as con:
        con.execute("UPDATE matriculas SET nota = ? WHERE id = ?", (nota, matricula_id))


def eliminar(matricula_id):
    with conexion() as con:
        con.execute("DELETE FROM matriculas WHERE id = ?", (matricula_id,))
