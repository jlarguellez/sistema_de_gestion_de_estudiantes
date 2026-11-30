"""Pruebas de las clases del modelo."""

import pytest

from modelos.curso import Curso
from modelos.docente import Docente
from modelos.estudiante import Estudiante
from modelos.matricula import Matricula
from modelos.usuario import Usuario


def crear_escenario():
    estudiante = Estudiante("100", "Ana", "Pérez", "ana@correo.com")
    docente = Docente("200", "Luis", "Gómez")
    curso = Curso("SW101", "Entornos de desarrollo", 3)
    curso.asignar_docente(docente)
    matricula = Matricula(estudiante, curso)
    estudiante.agregar_matricula(matricula)
    return estudiante, docente, curso, matricula


def test_promedio_sin_notas_es_cero():
    estudiante, *_ = crear_escenario()
    assert estudiante.obtener_promedio() == 0.0


def test_docente_registra_nota_y_se_calcula_promedio():
    estudiante, docente, _, matricula = crear_escenario()
    docente.registrar_nota(matricula, 4.5)
    assert estudiante.obtener_promedio() == 4.5


@pytest.mark.parametrize("nota", [-0.1, 5.1, 10])
def test_nota_fuera_de_rango_es_rechazada(nota):
    _, _, _, matricula = crear_escenario()
    with pytest.raises(ValueError):
        matricula.asignar_nota(nota)


def test_no_se_puede_matricular_dos_veces_en_el_mismo_curso():
    estudiante, _, curso, _ = crear_escenario()
    with pytest.raises(ValueError):
        estudiante.agregar_matricula(Matricula(estudiante, curso))


def test_docente_no_califica_cursos_ajenos():
    estudiante, _, _, _ = crear_escenario()
    otro = Docente("300", "Marta", "Ruiz")
    curso_ajeno = Curso("SW102", "Bases de datos", 3)
    matricula = Matricula(estudiante, curso_ajeno)
    with pytest.raises(PermissionError):
        otro.registrar_nota(matricula, 3.0)


def test_usuario_valida_contrasena_y_rol():
    usuario = Usuario("ana", "secreta1", "estudiante")
    assert usuario.iniciar_sesion("secreta1") is True
    assert usuario.iniciar_sesion("otra") is False
    with pytest.raises(ValueError):
        Usuario("ana", "123", "estudiante")
    with pytest.raises(ValueError):
        Usuario("ana", "secreta1", "invitado")
