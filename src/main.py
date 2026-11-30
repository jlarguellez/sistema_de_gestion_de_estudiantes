"""Punto de entrada del Sistema de Gestión de Estudiantes (SGE).

Versión básica por consola. Los datos se guardan en memoria y se pierden
al cerrar el programa; más adelante se reemplazarán por servicios y
repositorios con base de datos.
"""

from modelos.curso import Curso
from modelos.docente import Docente
from modelos.estudiante import Estudiante
from modelos.matricula import Matricula

estudiantes = {}
docentes = {}
cursos = {}

MENU = """
=== Sistema de Gestión de Estudiantes ===
1. Agregar estudiante
2. Listar estudiantes
3. Agregar docente
4. Crear curso
5. Matricular estudiante en un curso
6. Registrar nota
7. Ver matrículas y promedio de un estudiante
0. Salir
"""


def pedir(mensaje):
    return input(mensaje).strip()


def agregar_estudiante():
    documento = pedir("Documento: ")
    if documento in estudiantes:
        raise ValueError("Ya existe un estudiante con ese documento")
    estudiante = Estudiante(
        documento, pedir("Nombres: "), pedir("Apellidos: "), pedir("Correo: ")
    )
    estudiantes[documento] = estudiante
    print(f"Estudiante agregado: {estudiante}")


def listar_estudiantes():
    if not estudiantes:
        print("No hay estudiantes registrados.")
    for estudiante in estudiantes.values():
        print(f"- {estudiante} | {estudiante.correo}")


def agregar_docente():
    documento = pedir("Documento: ")
    if documento in docentes:
        raise ValueError("Ya existe un docente con ese documento")
    docente = Docente(documento, pedir("Nombres: "), pedir("Apellidos: "))
    docentes[documento] = docente
    print(f"Docente agregado: {docente}")


def crear_curso():
    codigo = pedir("Código del curso: ")
    if codigo in cursos:
        raise ValueError("Ya existe un curso con ese código")
    nombre = pedir("Nombre: ")
    creditos = int(pedir("Créditos: "))
    curso = Curso(codigo, nombre, creditos)
    documento = pedir("Documento del docente (Enter para asignarlo después): ")
    if documento:
        curso.asignar_docente(obtener(docentes, documento, "docente"))
    cursos[codigo] = curso
    print(f"Curso creado: {curso}")


def obtener(coleccion, clave, nombre):
    if clave not in coleccion:
        raise ValueError(f"No se encontró el {nombre} '{clave}'")
    return coleccion[clave]


def matricular():
    estudiante = obtener(estudiantes, pedir("Documento del estudiante: "), "estudiante")
    curso = obtener(cursos, pedir("Código del curso: "), "curso")
    estudiante.agregar_matricula(Matricula(estudiante, curso))
    print(f"{estudiante} matriculado en {curso}")


def registrar_nota():
    estudiante = obtener(estudiantes, pedir("Documento del estudiante: "), "estudiante")
    curso = obtener(cursos, pedir("Código del curso: "), "curso")
    if curso.docente is None:
        raise ValueError("El curso no tiene docente asignado")
    matricula = next((m for m in estudiante.matriculas if m.curso == curso), None)
    if matricula is None:
        raise ValueError("El estudiante no está matriculado en ese curso")
    valor = float(pedir("Nota (0.0 a 5.0): "))
    curso.docente.registrar_nota(matricula, valor)
    print("Nota registrada.")


def ver_estudiante():
    estudiante = obtener(estudiantes, pedir("Documento del estudiante: "), "estudiante")
    print(estudiante)
    if not estudiante.matriculas:
        print("  Sin matrículas.")
    for matricula in estudiante.matriculas:
        nota = matricula.nota if matricula.nota is not None else "sin nota"
        print(f"  {matricula.curso} -> {nota}")
    print(f"Promedio: {estudiante.obtener_promedio():.2f}")


ACCIONES = {
    "1": agregar_estudiante,
    "2": listar_estudiantes,
    "3": agregar_docente,
    "4": crear_curso,
    "5": matricular,
    "6": registrar_nota,
    "7": ver_estudiante,
}


def main():
    while True:
        print(MENU)
        opcion = pedir("Elige una opción: ")
        if opcion == "0":
            print("Hasta pronto.")
            break
        accion = ACCIONES.get(opcion)
        if accion is None:
            print("Opción no válida.")
            continue
        try:
            accion()
        except (ValueError, PermissionError) as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
