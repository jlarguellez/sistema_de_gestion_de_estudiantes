"""Aplicación web Flask del Sistema de Gestión de Estudiantes (SGE).

Ejecutar desde la carpeta src:  python app.py
"""

import os
from functools import wraps

from flask import (
    Flask, abort, flash, redirect, render_template, request, session, url_for
)

from repositorios.database import inicializar_bd
from servicios import (
    autenticacion_servicio,
    curso_servicio,
    estudiante_servicio,
    matricula_servicio,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SGE_SECRET", "clave-de-desarrollo-cambiar")


def requiere_rol(*roles):
    """Exige sesión iniciada y, opcionalmente, uno de los roles indicados."""
    def decorador(vista):
        @wraps(vista)
        def envoltura(*args, **kwargs):
            usuario = session.get("usuario")
            if not usuario:
                return redirect(url_for("login"))
            if roles and usuario["rol"] not in roles:
                abort(403)
            return vista(*args, **kwargs)
        return envoltura
    return decorador


@app.context_processor
def datos_globales():
    return {"usuario": session.get("usuario")}


@app.errorhandler(403)
def sin_permiso(_error):
    flash("No tienes permiso para ver esa página.", "error")
    return redirect(url_for("inicio"))


@app.template_filter("nota")
def formatear_nota(valor):
    return "Sin nota" if valor is None else f"{valor:.1f}"


# ---------- Sesión ----------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        datos = autenticacion_servicio.autenticar(
            request.form.get("usuario"), request.form.get("contrasena")
        )
        if datos:
            session["usuario"] = datos
            return redirect(url_for("inicio"))
        flash("Usuario o contraseña incorrectos.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@requiere_rol()
def inicio():
    usuario = session["usuario"]
    if usuario["rol"] == "estudiante":
        return redirect(url_for("boletin", documento=usuario["referencia"]))
    resumen = None
    if usuario["rol"] == "administrador":
        resumen = {
            "estudiantes": len(estudiante_servicio.listar()),
            "docentes": len(curso_servicio.listar_docentes()),
            "cursos": len(curso_servicio.listar_cursos()),
            "matriculas": len(matricula_servicio.listar()),
        }
    return render_template("inicio.html", resumen=resumen)


# ---------- Estudiantes (administrador) ----------

@app.route("/estudiantes")
@requiere_rol("administrador")
def estudiantes():
    texto = request.args.get("q", "").strip()
    return render_template(
        "estudiantes.html", estudiantes=estudiante_servicio.listar(texto), q=texto
    )


@app.route("/estudiantes/nuevo", methods=["GET", "POST"])
@requiere_rol("administrador")
def estudiante_nuevo():
    datos = {}
    if request.method == "POST":
        datos = request.form
        try:
            estudiante_servicio.crear(
                datos.get("documento"), datos.get("nombres"), datos.get("apellidos"),
                datos.get("correo"), datos.get("contrasena"),
            )
            flash("Estudiante creado.", "ok")
            return redirect(url_for("estudiantes"))
        except ValueError as error:
            flash(str(error), "error")
    return render_template("estudiante_form.html", datos=datos, editar=False)


@app.route("/estudiantes/<documento>/editar", methods=["GET", "POST"])
@requiere_rol("administrador")
def estudiante_editar(documento):
    try:
        datos = estudiante_servicio.obtener(documento)
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("estudiantes"))
    if request.method == "POST":
        datos = {**request.form, "documento": documento}
        try:
            estudiante_servicio.actualizar(
                documento, request.form.get("nombres"), request.form.get("apellidos"),
                request.form.get("correo"),
            )
            flash("Cambios guardados.", "ok")
            return redirect(url_for("estudiantes"))
        except ValueError as error:
            flash(str(error), "error")
    return render_template("estudiante_form.html", datos=datos, editar=True)


@app.route("/estudiantes/<documento>/eliminar", methods=["POST"])
@requiere_rol("administrador")
def estudiante_eliminar(documento):
    try:
        estudiante_servicio.eliminar(documento)
        flash("Estudiante eliminado.", "ok")
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("estudiantes"))


@app.route("/estudiantes/<documento>/boletin")
@requiere_rol("administrador", "estudiante")
def boletin(documento):
    usuario = session["usuario"]
    if usuario["rol"] == "estudiante" and usuario["referencia"] != documento:
        abort(403)
    try:
        datos = estudiante_servicio.boletin(documento)
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("inicio"))
    return render_template("boletin.html", **datos)


# ---------- Docentes (administrador) ----------

@app.route("/docentes", methods=["GET", "POST"])
@requiere_rol("administrador")
def docentes():
    datos = {}
    if request.method == "POST":
        datos = request.form
        try:
            curso_servicio.crear_docente(
                datos.get("documento"), datos.get("nombres"), datos.get("apellidos"),
                datos.get("correo"), datos.get("contrasena"),
            )
            flash("Docente creado.", "ok")
            return redirect(url_for("docentes"))
        except ValueError as error:
            flash(str(error), "error")
    return render_template(
        "docentes.html", docentes=curso_servicio.listar_docentes(), datos=datos
    )


# ---------- Cursos ----------

@app.route("/cursos", methods=["GET", "POST"])
@requiere_rol("administrador", "docente")
def cursos():
    usuario = session["usuario"]
    es_admin = usuario["rol"] == "administrador"
    datos = {}
    if request.method == "POST":
        if not es_admin:
            abort(403)
        datos = request.form
        try:
            curso_servicio.crear_curso(
                datos.get("codigo"), datos.get("nombre"), datos.get("creditos"),
                datos.get("docente"),
            )
            flash("Curso creado.", "ok")
            return redirect(url_for("cursos"))
        except ValueError as error:
            flash(str(error), "error")
    filtro = None if es_admin else usuario["referencia"]
    return render_template(
        "cursos.html",
        cursos=curso_servicio.listar_cursos(filtro),
        docentes=curso_servicio.listar_docentes() if es_admin else [],
        datos=datos,
        es_admin=es_admin,
    )


@app.route("/cursos/<codigo>")
@requiere_rol("administrador", "docente")
def curso_detalle(codigo):
    usuario = session["usuario"]
    try:
        curso = curso_servicio.obtener_curso(codigo)
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("cursos"))
    es_docente = usuario["rol"] == "docente"
    if es_docente and curso["docente_documento"] != usuario["referencia"]:
        abort(403)
    return render_template(
        "curso_detalle.html",
        curso=curso,
        matriculados=curso_servicio.matriculados(codigo),
        es_docente=es_docente,
    )


@app.route("/cursos/<codigo>/estado", methods=["POST"])
@requiere_rol("administrador")
def curso_estado(codigo):
    try:
        curso_servicio.alternar_estado(codigo)
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("cursos"))


# ---------- Matrículas y notas ----------

@app.route("/matriculas", methods=["GET", "POST"])
@requiere_rol("administrador")
def matriculas():
    if request.method == "POST":
        try:
            matricula_servicio.matricular(
                request.form.get("estudiante"), request.form.get("curso")
            )
            flash("Matrícula registrada.", "ok")
        except ValueError as error:
            flash(str(error), "error")
        return redirect(url_for("matriculas"))
    return render_template(
        "matriculas.html",
        matriculas=matricula_servicio.listar(),
        estudiantes=estudiante_servicio.listar(),
        cursos=[c for c in curso_servicio.listar_cursos() if c["activo"]],
    )


@app.route("/matriculas/<int:matricula_id>/eliminar", methods=["POST"])
@requiere_rol("administrador")
def matricula_eliminar(matricula_id):
    matricula_servicio.desmatricular(matricula_id)
    flash("Matrícula eliminada.", "ok")
    return redirect(url_for("matriculas"))


@app.route("/matriculas/<int:matricula_id>/nota", methods=["POST"])
@requiere_rol("docente")
def registrar_nota(matricula_id):
    codigo = request.form.get("curso", "")
    try:
        matricula_servicio.registrar_nota(
            matricula_id, request.form.get("nota"), session["usuario"]["referencia"]
        )
        flash("Nota guardada.", "ok")
    except PermissionError:
        abort(403)
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("curso_detalle", codigo=codigo))


def preparar():
    inicializar_bd()
    autenticacion_servicio.crear_administrador_inicial()


preparar()

if __name__ == "__main__":
    app.run(debug=True)
