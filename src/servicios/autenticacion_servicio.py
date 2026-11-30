"""Servicio de autenticación: inicio de sesión y usuario administrador inicial."""

from modelos.usuario import Usuario
from repositorios import usuario_repositorio

ADMIN_USUARIO = "admin"
ADMIN_CONTRASENA = "admin123"  # Cámbiala antes de usar el sistema de verdad


def autenticar(nombre_usuario, contrasena):
    """Devuelve los datos de sesión si las credenciales son correctas, o None."""
    fila = usuario_repositorio.buscar((nombre_usuario or "").strip())
    if fila is None:
        return None
    usuario = Usuario.desde_hash(
        fila["nombre_usuario"], fila["sal"], fila["contrasena_hash"], fila["rol"]
    )
    if not usuario.iniciar_sesion(contrasena or ""):
        return None
    return {
        "nombre_usuario": usuario.nombre_usuario,
        "rol": usuario.rol,
        "referencia": fila["referencia"],
    }


def crear_administrador_inicial():
    """Crea el usuario admin la primera vez que se ejecuta el sistema."""
    if usuario_repositorio.contar() == 0:
        usuario_repositorio.guardar(
            Usuario(ADMIN_USUARIO, ADMIN_CONTRASENA, "administrador")
        )
