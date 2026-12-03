# Nuisance — Reportes Ciudadanos y Análisis Urbano

Plataforma modular para recoger incidencias urbanas anónimas (**ruido, basura y mobiliario roto**) y detectar automáticamente zonas problemáticas y picos semanales mediante análisis espacial e IA ligera.

---

## Vista previa

![Panel Urbano de Nuisance](documentacion/preview.png)

---

## Arquitectura

Cinco contenedores Docker aislados en dos redes (`frontnet` y `backnet`), donde **Nginx** es el único punto expuesto (puerto 80) y **Java** actúa como única puerta hacia la base de datos:

```mermaid
flowchart LR
    Usuario((Ciudadano)) -->|HTTP :80| Nginx["Nginx"]
    Nginx -->|X-Forwarded-For| UI["Streamlit UI"]
    UI -->|REST API| API["Java Spring Boot"]
    API <-->|api_java| DB[("PostgreSQL 16")]
    Py["Python Worker\nDBSCAN / Z-Score / IA"] <-->|analisis_python| DB
```

| Servicio | Stack | Función |
| :--- | :--- | :--- |
| **`nginx`** | Nginx | *Reverse proxy* en puerto 80; propaga la IP real vía `X-Forwarded-For`. |
| **`dashboard`** | Python · Streamlit · PyDeck | Mapa interactivo, métricas, alertas y formulario ciudadano. |
| **`backend-java`** | Java · Spring Boot | API REST, dominio OO, reglas anti-abuso (HTTP 429) y lectura de análisis. |
| **`db`** | PostgreSQL 16 | Persistencia con roles separados por mínimo privilegio (`db/init.sh`). |
| **`analisis-python`** | Python · Scikit-Learn · Pandas | *Worker* periódico: *clustering* DBSCAN, anomalías (*z-score*) y urgencia. |

---

## Puntos clave

* **POO y Patrones en Java:** Jerarquía de reportes (`Reporte` $\rightarrow$ `ReporteRuido`, `ReporteBasura`, `ReporteMobiliarioRoto`), patrón **Repository** y motor anti-abuso con patrón **Strategy** (`Honeypot`, `Cooldown` 5 min, `CuotaDiaria` 15/24 h y `Duplicados` exactos en la misma zona durante 24 h).
* **Privacidad y Seguridad (RGPD):** Nunca se almacenan IPs en claro (solo *hash* HMAC-SHA256); la red `backnet` es interna (`internal: true`) y cada servicio usa su propio usuario SQL sin permisos de borrado.
* **Clasificación de Urgencia:** Estrategia intercambiable (`MODO_IA=reglas` por defecto en local, o modo `llm` opcional que requiere dar salida a internet al *worker*).

---

## Arranque rápido

```bash
# 1. Clonar el repositorio y crear el archivo de entorno
git clone [https://github.com/disaredondo/Nuisance.git](https://github.com/disaredondo/Nuisance.git) && cd Nuisance
cp .env.example .env
# Edita .env antes de arrancar: cambia las contraseñas de BD y IP_HASH_SECRET

# 2. Levantar los 5 contenedores
docker compose up -d --build

# 3. Poblar datos de demostración e histórico de 6 semanas (necesario para el z-score)
docker compose --profile tools run --rm sembrador python generar_datos.py
docker compose --profile tools run --rm sembrador python sembrar_historico.py

# 4. Ejecutar el ciclo inicial de análisis (DBSCAN, z-score y urgencia)
docker compose restart analisis-python
```

Accede a la aplicación en **`http://localhost`**.

> **Nota sobre pruebas en local:** Al ejecutar en local o bajo Docker Desktop, todos los navegadores entran a Nginx a través de la pasarela interna de Docker y comparten la misma IP, por lo que el *cooldown* de 5 minutos actúa de forma global durante las pruebas. En un servidor Linux nativo, Nginx propaga la IP pública real de cada cliente.

### Detener o reiniciar desde cero

```bash
# Detener los contenedores conservando los datos
docker compose down

# Detener y borrar el volumen de PostgreSQL para empezar limpio (elimina todos los datos)
docker compose down -v
```

---

## Mejoras futuras

* Terminación HTTPS/TLS en Nginx (Let's Encrypt).
* Selección de coordenadas haciendo clic directamente en el mapa.
* Panel privado de moderación para gestión de estados (`PENDIENTE` $\rightarrow$ `RESUELTO`).