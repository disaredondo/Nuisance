import json
import numpy as np
from psycopg.types.json import Json
from sklearn.cluster import DBSCAN
from db import cargar_reportes, obtener_conexion

RADIO_TIERRA_METROS = 6371000.0
EPS_METROS = 350
MIN_SAMPLES = 15


def calcular_zonas_calientes():
    df = cargar_reportes()

    coords_rad = np.radians(df[["latitud", "longitud"]].to_numpy())
    eps_rad = EPS_METROS / RADIO_TIERRA_METROS

    modelo = DBSCAN(eps=eps_rad, min_samples=MIN_SAMPLES, metric="haversine")
    df["cluster"] = modelo.fit_predict(coords_rad)

    zonas_ids = sorted([int(c) for c in df["cluster"].unique() if c != -1])
    total_ruido = int((df["cluster"] == -1).sum())

    lista_zonas = []
    for z_id in zonas_ids:
        sub = df[df["cluster"] == z_id]
        conteo = sub["categoria"].value_counts().to_dict()
        categoria_dom = sub["categoria"].mode()[0]

        lista_zonas.append({
            "id": z_id,
            "centro": {
                "latitud": round(float(sub["latitud"].mean()), 6),
                "longitud": round(float(sub["longitud"].mean()), 6),
            },
            "numero_reportes": int(len(sub)),
            "categoria_dominante": categoria_dom,
            "conteo_categorias": {k: int(v) for k, v in conteo.items()},
        })

    return {
        "tipo_analisis": "ZONAS_CALIENTES",
        "parametros_dbscan": {
            "eps_metros": EPS_METROS,
            "min_samples": MIN_SAMPLES,
        },
        "resumen": {
            "total_reportes_analizados": int(len(df)),
            "zonas_detectadas": len(lista_zonas),
            "reportes_ruido_aislados": total_ruido,
        },
        "zonas": lista_zonas,
    }


def guardar_y_verificar(resultado_json):
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO analisis_resultados (tipo_analisis, datos_json)
                VALUES (%s, %s)
                RETURNING id, fecha_generacion;
                """,
                ("ZONAS_CALIENTES", Json(resultado_json)),
            )
            fila_id, fecha = cur.fetchone()
            conn.commit()
            print(f"Insertado en analisis_resultados -> id={fila_id}, fecha={fecha}")

            cur.execute(
                "SELECT id, tipo_analisis, datos_json FROM analisis_resultados WHERE id = %s;",
                (fila_id,),
            )
            _, tipo, datos = cur.fetchone()
            print(f"\n--- Verificación SELECT ({tipo}) ---")
            print(json.dumps(datos, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    resultado = calcular_zonas_calientes()
    guardar_y_verificar(resultado)