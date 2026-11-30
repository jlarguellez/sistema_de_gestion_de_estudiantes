"""Lógica de negocio de estudiantes."""

from modelos.estudiante import Estudiante
from modelos.matricula import Matricula
from modelos.usuario import Usuario
from repositorios import (
    estudiante_repositorio,
    matricula_repositorio,
    usuario_repositorio,
)


def _validar(documento, nombres, apellidos, correo):
    estudiante = Estudiante(
        (documento or "").strip(),
        (nombres or "").strip(),
        (apellidos or "").strip(),
        (correo or "").strip(),
    )
    if not estudiante.nombres or not estudiante.apellidos:
        raise ValueError("Los nombres y apellidos son obligatorios")
    if estudiante.correo and "@" not in estudiante.correo:
        raise ValueError("El correo no es válido")
    return estudiante


def crear(documento, nombres, apellidos, correo, contrasena):
    estudiante = _validar(documento, nombres, apellidos, correo)
    if estudiante_repositorio.buscar_por_documento(estudiante.documento):
        raise ValueError("Ya existe un estudiante con ese documento")
    if usuario_repositorio.buscar(estudiante.documento):
        raise ValueError("Ya existe un usuario con ese documento")
    usuario = Usuario(estudiante.documento, contrasena or "", "estudiante")
    estudiante_repositorio.guardar(
        estudiante.documento, estudiante.nombres, estudiante.apellidos, estudiante.correo
    )
    usuario_repositorio.guardar(usuario, referencia=estudiante.documento)
    return estudiante


def actualizar(documento, nombres, apellidos, correo):
    obtener(documento)
    estudiante = _validar(documento, nombres, apellidos, correo)
    estudiante_repositorio.actualizar(
        estudiante.documento, estudiante.nombres, estudiante.apellidos, estudiante.correo
    )


def eliminar(documento):
    obtener(documento)
    estudiante_repositorio.eliminar(documento)
    usuario_repositorio.eliminar_por_referencia(documento, "estudiante")


def obtener(documento):
    fila = estudiante_repositorio.buscar_por_documento(documento)
    if fila is None:
        raise ValueError("No se encontró el estudiante")
    return fila


def listar(texto=""):
    return estudiante_repositorio.listar((texto or "").strip())


def boletin(documento):
    """Devuelve el estudiante, sus cursos con nota y su promedio."""
    fila = obtener(documento)
    estudiante = Estudiante(
        fila["documento"], fila["nombres"], fila["apellidos"], fila["correo"]
    )
    notas = matricula_repositorio.listar_por_estudiante(documento)
    for registro in notas:
        matricula = Matricula(estudiante, registro["curso_codigo"])
        matricula.nota = registro["nota"]
        estudiante.matriculas.append(matricula)
    return {
        "estudiante": fila,
        "notas": notas,
        "promedio": estudiante.obtener_promedio(),
    }
