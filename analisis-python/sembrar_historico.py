import os
import random
import datetime as dt
import psycopg
from psycopg.types.json import Json
from pathlib import Path
from dotenv import load_dotenv
from config_zonas import ZONAS_REFERENCIA

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")
random.seed(666)
ahora = dt.datetime.now()
filas = []

# 1. Semanas pasadas (-5 a -1): comportamiento normal
for semana_atras in range(5, 0, -1):
    for zona in ZONAS_REFERENCIA:
        cantidad = random.randint(5, 10)
        for i in range(cantidad):
            lat = round(zona["lat"] + random.uniform(-0.002, 0.002), 6)
            lon = round(zona["lon"] + random.uniform(-0.002, 0.002), 6)  # <-- Faltaba esta línea
            fecha = ahora - dt.timedelta(weeks=semana_atras, days=random.randint(0, 6))

            filas.append((
                zona["categoria_dominante"],
                f"Reporte historico S-{semana_atras} en {zona['nombre']} #{i}",
                lat,
                lon,
                fecha,
                Json({"historico": True}),
            ))

# 2. Semana actual (semana 0): tráfico normal en las 4 zonas
for zona in ZONAS_REFERENCIA:
    for i in range(6):
        lat = round(zona["lat"] + random.uniform(-0.002, 0.002), 6)
        lon = round(zona["lon"] + random.uniform(-0.002, 0.002), 6)
        fecha = ahora - dt.timedelta(days=random.randint(0, 1))

        filas.append((
            zona["categoria_dominante"],
            f"Reporte semana actual en {zona['nombre']} #{i}",
            lat,
            lon,
            fecha,
            Json({"historico": True}),
        ))

# 3. Pico anómalo forzado en Cerdanyola (BASURA) esta semana para disparar el z-score
cerdanyola = ZONAS_REFERENCIA[1]
for i in range(35):
    lat = round(cerdanyola["lat"] + random.uniform(-0.002, 0.002), 6)
    lon = round(cerdanyola["lon"] + random.uniform(-0.002, 0.002), 6)
    fecha = ahora - dt.timedelta(days=random.randint(0, 1))

    filas.append((
        "BASURA",
        f"Pico anomalo contenedores en Cerdanyola #{i}",
        lat,
        lon,
        fecha,
        Json({"tipoResiduo": "Organico", "contenedorDesbordado": True}),
    ))

# 4. Guardar todo en PostgreSQL
with psycopg.connect(
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=os.getenv("DB_PORT", "5432"),
    dbname=os.getenv("POSTGRES_DB", "reportes_db"),
    user=os.getenv("POSTGRES_USER", "postgres"),
    password=os.environ["POSTGRES_PASSWORD"],
) as conn:
    with conn.cursor() as cur:
        #cur.execute("TRUNCATE TABLE reportes, analisis_resultados RESTART IDENTITY;")  # Descomentar si quieres limpiar la tabla antes de insertar
        cur.executemany(
            """
            INSERT INTO reportes (categoria, descripcion, latitud, longitud, fecha_creacion, detalles_json)
            VALUES (%s, %s, %s, %s, %s, %s);
            """,
            filas,
        )
    conn.commit()

print(f"Insertados {len(filas)} reportes en 6 semanas.")