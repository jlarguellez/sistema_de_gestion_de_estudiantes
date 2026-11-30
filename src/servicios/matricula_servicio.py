"""Lógica de negocio de matrículas y notas."""

from modelos.matricula import Matricula
from repositorios import (
    curso_repositorio,
    estudiante_repositorio,
    matricula_repositorio,
)


def matricular(documento, codigo):
    if not estudiante_repositorio.buscar_por_documento(documento):
        raise ValueError("Selecciona un estudiante válido")
    curso = curso_repositorio.buscar(codigo)
    if curso is None:
        raise ValueError("Selecciona un curso válido")
    if not curso["activo"]:
        raise ValueError("El curso está inactivo")
    if matricula_repositorio.existe(documento, codigo):
        raise ValueError("El estudiante ya está matriculado en ese curso")
    matricula_repositorio.guardar(documento, codigo)


def desmatricular(matricula_id):
    matricula_repositorio.eliminar(matricula_id)


def listar():
    return matricula_repositorio.listar()


def registrar_nota(matricula_id, valor, docente_documento):
    """Guarda la nota si la matrícula pertenece a un curso del docente."""
    fila = matricula_repositorio.buscar(matricula_id)
    if fila is None:
        raise ValueError("No se encontró la matrícula")
    if fila["docente_documento"] != docente_documento:
        raise PermissionError("El docente no dicta este curso")
    try:
        numero = float(str(valor).replace(",", "."))
    except ValueError:
        raise ValueError("La nota debe ser un número")
    # La regla del rango (0.0 a 5.0) vive en el modelo Matricula
    validador = Matricula(fila["estudiante_documento"], fila["curso_codigo"])
    validador.asignar_nota(numero)
    matricula_repositorio.actualizar_nota(matricula_id, validador.nota)
    return fila["curso_codigo"]
