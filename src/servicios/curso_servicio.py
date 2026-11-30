"""Lógica de negocio de cursos y docentes."""

from modelos.curso import Curso
from modelos.docente import Docente
from modelos.usuario import Usuario
from repositorios import (
    curso_repositorio,
    docente_repositorio,
    matricula_repositorio,
    usuario_repositorio,
)


def crear_docente(documento, nombres, apellidos, correo, contrasena):
    docente = Docente(
        (documento or "").strip(),
        (nombres or "").strip(),
        (apellidos or "").strip(),
        (correo or "").strip(),
    )
    if not docente.nombres or not docente.apellidos:
        raise ValueError("Los nombres y apellidos son obligatorios")
    if docente.correo and "@" not in docente.correo:
        raise ValueError("El correo no es válido")
    if docente_repositorio.buscar_por_documento(docente.documento):
        raise ValueError("Ya existe un docente con ese documento")
    if usuario_repositorio.buscar(docente.documento):
        raise ValueError("Ya existe un usuario con ese documento")
    usuario = Usuario(docente.documento, contrasena or "", "docente")
    docente_repositorio.guardar(
        docente.documento, docente.nombres, docente.apellidos, docente.correo
    )
    usuario_repositorio.guardar(usuario, referencia=docente.documento)


def listar_docentes():
    return docente_repositorio.listar()


def crear_curso(codigo, nombre, creditos, docente_documento=None):
    try:
        creditos = int(creditos)
    except (TypeError, ValueError):
        raise ValueError("Los créditos deben ser un número entero")
    curso = Curso((codigo or "").strip(), (nombre or "").strip(), creditos)
    if not curso.nombre:
        raise ValueError("El nombre del curso es obligatorio")
    if curso_repositorio.buscar(curso.codigo):
        raise ValueError("Ya existe un curso con ese código")
    docente_documento = (docente_documento or "").strip() or None
    if docente_documento and not docente_repositorio.buscar_por_documento(docente_documento):
        raise ValueError("El docente seleccionado no existe")
    curso_repositorio.guardar(curso.codigo, curso.nombre, curso.creditos, docente_documento)


def listar_cursos(docente_documento=None):
    return curso_repositorio.listar(docente_documento)


def obtener_curso(codigo):
    curso = curso_repositorio.buscar(codigo)
    if curso is None:
        raise ValueError("No se encontró el curso")
    return curso


def alternar_estado(codigo):
    curso = obtener_curso(codigo)
    curso_repositorio.cambiar_estado(codigo, not curso["activo"])


def matriculados(codigo):
    return matricula_repositorio.listar_por_curso(codigo)
