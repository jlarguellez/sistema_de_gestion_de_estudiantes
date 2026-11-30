"""Prueba de flujo completo de la aplicación web con una base de datos temporal."""

import pytest


@pytest.fixture()
def cliente(tmp_path, monkeypatch):
    monkeypatch.setenv("SGE_DB", str(tmp_path / "prueba.db"))
    import app as aplicacion

    aplicacion.preparar()
    aplicacion.app.config["TESTING"] = True
    return aplicacion.app.test_client()


def entrar(cliente, usuario, contrasena):
    return cliente.post("/login", data={"usuario": usuario, "contrasena": contrasena},
                        follow_redirects=True)


def test_flujo_completo(cliente):
    # Acceso protegido
    assert cliente.get("/estudiantes").status_code == 302
    assert b"incorrectos" in entrar(cliente, "admin", "mala").data

    # Administrador crea docente, curso, estudiante y matrícula
    entrar(cliente, "admin", "admin123")
    cliente.post("/docentes", data={"documento": "200", "nombres": "Luis", "apellidos": "Gómez",
                                    "correo": "", "contrasena": "docente1"})
    cliente.post("/cursos", data={"codigo": "SW101", "nombre": "Entornos", "creditos": "3",
                                  "docente": "200"})
    cliente.post("/estudiantes/nuevo", data={"documento": "100", "nombres": "Ana",
                                             "apellidos": "Pérez", "correo": "a@b.co",
                                             "contrasena": "estudiante1"})
    duplicado = cliente.post("/estudiantes/nuevo", data={"documento": "100", "nombres": "X",
                                                         "apellidos": "Y", "correo": "",
                                                         "contrasena": "estudiante1"})
    assert "Ya existe un estudiante".encode() in duplicado.data
    cliente.post("/matriculas", data={"estudiante": "100", "curso": "SW101"})
    assert "Pérez".encode() in cliente.get("/matriculas").data
    cliente.get("/logout")

    # Docente registra una nota válida y una inválida
    entrar(cliente, "200", "docente1")
    assert b"Entornos" in cliente.get("/cursos").data
    cliente.post("/matriculas/1/nota", data={"nota": "4,5", "curso": "SW101"})
    invalida = cliente.post("/matriculas/1/nota", data={"nota": "7", "curso": "SW101"},
                            follow_redirects=True)
    assert b"entre 0.0 y 5.0" in invalida.data
    assert cliente.get("/estudiantes", follow_redirects=True).status_code == 200
    cliente.get("/logout")

    # Estudiante ve su boletín y no el de otros
    resp = entrar(cliente, "100", "estudiante1")
    assert b"4.5" in resp.data
    assert cliente.get("/estudiantes/999/boletin").status_code == 302
