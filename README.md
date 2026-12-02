# Nuisance — Reportes Ciudadanos y Análisis Urbano

Plataforma modular para recoger incidencias urbanas anónimas (**ruido, basura y mobiliario roto**) y detectar automáticamente zonas problemáticas y picos semanales mediante análisis espacial e IA ligera.

---

## Vista previa

![Panel Urbano de Nuisance](Diagramas/preview.png)---

## Arquitectura

Cinco contenedores Docker aislados en dos redes (`frontnet` y `backnet`), donde **Nginx** es el único punto expuesto (puerto 80) y **Java** actúa como única puerta hacia la base de datos:

```mermaid
flowchart LR
    Usuario((Ciudadano)) -->|HTTP :80| Nginx[Nginx]
    Nginx -->|X-Forwarded-For| UI[Streamlit UI]
    UI -->|REST API| API[Java Spring Boot]
    API <-->|api_java| DB[(PostgreSQL 16)]
    Py[Python Worker\nDBSCAN / Z-Score / IA] <-->|analisis_python| DB