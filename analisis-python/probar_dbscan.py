import numpy as np
from sklearn.cluster import DBSCAN
from db import cargar_reportes

RADIO_TIERRA_METROS = 6371000.0


def ejecutar_prueba(df, eps_metros, min_samples):
    # 1. Convertir latitud y longitud a radianes (obligatorio para métrica haversine)
    coords_rad = np.radians(df[["latitud", "longitud"]].to_numpy())
    eps_rad = eps_metros / RADIO_TIERRA_METROS

    # 2. Ejecutar DBSCAN
    modelo = DBSCAN(eps=eps_rad, min_samples=min_samples, metric="haversine")
    etiquetas = modelo.fit_predict(coords_rad)

    df_temp = df.copy()
    df_temp["cluster"] = etiquetas

    zonas_validas = sorted([c for c in set(etiquetas) if c != -1])
    total_ruido = int((etiquetas == -1).sum())

    print(f"\n=== PRUEBA: eps={eps_metros}m | min_samples={min_samples} ===")
    print(f"Zonas detectadas: {len(zonas_validas)} -> IDs: {zonas_validas}")
    print(f"Reportes marcados como ruido (-1): {total_ruido} de {len(df)}")

    for z_id in zonas_validas:
        sub = df_temp[df_temp["cluster"] == z_id]
        lat_centro = sub["latitud"].mean()
        lon_centro = sub["longitud"].mean()
        cat_dom = sub["categoria"].mode()[0]
        print(
            f"  Zona {z_id}: {len(sub)} reportes | "
            f"Centro=({lat_centro:.4f}, {lon_centro:.4f}) | "
            f"Dominante={cat_dom}"
        )


if __name__ == "__main__":
    df = cargar_reportes()
    for eps_m, min_s in [(100, 20), (350, 15), (3000, 5)]:
        ejecutar_prueba(df, eps_m, min_s)