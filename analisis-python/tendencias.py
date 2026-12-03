import itertools
import pandas as pd
from psycopg.types.json import Json
import db
from config_zonas import asignar_zona


def calcular_tendencias() -> dict:
    df = db.cargar_reportes()
    if df.empty:
        return {"estado": "sin_datos", "anomalias": [], "resumen_semanal": []}

    df["zona"] = df.apply(lambda fila: asignar_zona(fila["latitud"], fila["longitud"]), axis=1)
    df["semana"] = pd.to_datetime(df["fecha_creacion"]).dt.to_period("W").astype(str)

    semanas = sorted(df["semana"].unique())
    semana_actual = semanas[-1]

    if len(semanas) < 3:
        return {
            "estado": "historico_insuficiente",
            "semana_analizada": semana_actual,
            "anomalias": [],
            "resumen_semanal": [],
        }

    # Rejilla completa para que las semanas con 0 reportes cuenten como 0 y no falseen media/desviación
    zonas = df["zona"].unique()
    categorias = df["categoria"].unique()
    rejilla = pd.DataFrame(
        list(itertools.product(zonas, categorias, semanas)),
        columns=["zona", "categoria", "semana"],
    )

    conteos_reales = df.groupby(["zona", "categoria", "semana"]).size().reset_index(name="conteo")
    conteos = rejilla.merge(conteos_reales, on=["zona", "categoria", "semana"], how="left").fillna({"conteo": 0})
    conteos["conteo"] = conteos["conteo"].astype(int)

    anomalias = []
    resumen_semanal = []

    for (zona, cat), grupo in conteos.groupby(["zona", "categoria"]):
        fila_actual = grupo[grupo["semana"] == semana_actual]
        x = int(fila_actual["conteo"].iloc[0]) if not fila_actual.empty else 0
        pasado = grupo[grupo["semana"] < semana_actual]["conteo"]

        if len(pasado) < 2:
            continue

        media = float(pasado.mean())
        desv = float(pasado.std(ddof=0))
        z = (x - media) / desv if desv > 0 else (3.0 if x > media else 0.0)

        tendencia = "ALTA" if z >= 2.0 else ("BAJA" if z <= -2.0 else "NORMAL")

        registro = {
            "zona": zona,
            "categoria": cat,
            "actual": x,
            "media_historica": round(media, 2),
            "desviacion_std": round(desv, 2),
            "z_score": round(z, 2),
            "tendencia": tendencia,
        }
        resumen_semanal.append(registro)

        if z >= 2.0:
            anomalias.append(registro)

    return {
        "estado": "ok",
        "semana_analizada": semana_actual,
        "total_anomalias": len(anomalias),
        "anomalias": anomalias,
        "resumen_semanal": resumen_semanal,
    }

def guardar_tendencias(resultado: dict) -> None:
    with db.obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO analisis_resultados (tipo_analisis, datos_json)
                VALUES (%s, %s);
                """,
                ("TENDENCIAS_ANOMALIAS", Json(resultado)),
            )
        conn.commit()


if __name__ == "__main__":
    resultado = calcular_tendencias()
    guardar_tendencias(resultado)
    print(f"Tendencias guardadas en BD. Estado: {resultado['estado']} | Anomalías: {len(resultado['anomalias'])}")
    for a in resultado["anomalias"]:
        print(f"  -> {a['zona']} ({a['categoria']}): actual={a['actual']}, media={a['media_historica']}, z={a['z_score']}")