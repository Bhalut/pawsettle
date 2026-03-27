# Pawsettle - Sistema de Gestión de Reclamaciones de Mascotas

Pawsettle es una plataforma moderna para la gestión de seguros y reclamaciones de mascotas, diseñada para automatizar el procesamiento de facturas y la validación de coberturas.

## Características Principales

- **Gestión de Mascotas**: Registro y seguimiento de historial médico.
- **Procesamiento de Reclamaciones**: Flujo de trabajo automatizado para la revisión de facturas.
- **Validación con IA**: Análisis de facturas mediante SHA-256 para prevenir fraudes.
- **Interfaz Intuitiva**: Dashboard dinámico realizado con Vue 3 y Vite.

## Arquitectura

El proyecto sigue una arquitectura modular y limpia:

- **Backend**: Django & Django REST Framework (Monolito modular).
- **Frontend**: Vue 3 SPA con Pinia (Gestión de estado) y Vite.
- **Base de Datos**: PostgreSQL (Producción) / SQLite (Desarrollo).

## Comenzar

1. **Backend**:
   ```bash
   cd backend
   uv install
   uv run python manage.py migrate
   uv run python manage.py runserver
   ```

2. **Frontend**:
   ```bash
   cd frontend
   pnpm install
   pnpm run dev
   ```

## Licencia

Este proyecto está bajo la Licencia MIT.
