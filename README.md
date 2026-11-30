# SGE – Sistema de Gestión de Estudiantes

Prototipo web para gestionar estudiantes, docentes, cursos, matrículas y notas
en una institución educativa pequeña. Proyecto de Entornos de desarrollo de software.

## Requisitos

- Python 3.10 o superior

## Instalación

```powershell
pip install -r requirements.txt
```

## Ejecutar la aplicación web

```powershell
cd src
python app.py
```

Abre http://127.0.0.1:5000 en el navegador.

- Usuario inicial: `admin`
- Contraseña inicial: `admin123` (cámbiala en cuanto sea posible)

El administrador crea docentes y estudiantes; cada uno entra con su **documento**
como usuario y la contraseña inicial que se le asignó.

La base de datos `sge.db` (SQLite) se crea sola en la raíz del proyecto.

## Versión de consola (sin base de datos)

```powershell
cd src
python main.py
```

## Pruebas

```powershell
pytest
```

## Estructura

```
sge/
├── docs/               documentación y diagramas UML
├── src/
│   ├── app.py          aplicación web Flask (capa de presentación)
│   ├── main.py         versión de consola
│   ├── modelos/        clases del dominio
│   ├── servicios/      lógica de negocio
│   ├── repositorios/   acceso a datos (SQLite)
│   ├── templates/      páginas HTML
│   └── static/css/     estilos
├── tests/              pruebas con pytest
├── requirements.txt
└── README.md
```

## Arquitectura

Tres capas: presentación (Flask y plantillas) → lógica de negocio (servicios) →
acceso a datos (repositorios con SQLite).
