import math
import pandas as pd

MUNICIPIOS_REFERENCIA = {
    "Santa Coloma de Gramenet": (41.4515, 2.2081),
    "Cerdanyola del Vallès": (41.4911, 2.1408),
    "Horta (Barcelona)": (41.4295, 2.1601),
    "Sant Martí (Barcelona)": (41.4186, 2.1994),
}


def distancia_metros(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def municipio_mas_cercano(lat: float, lon: float) -> str:
    mejor_nombre = "Zona dispersa"
    menor_dist = float("inf")
    for nombre, (clat, clon) in MUNICIPIOS_REFERENCIA.items():
        d = distancia_metros(lat, lon, clat, clon)
        if d < menor_dist:
            menor_dist = d
            mejor_nombre = nombre
    return mejor_nombre if menor_dist <= 3000 else "Zona dispersa"


def enriquecer_reportes(reportes: list[dict], centro_usuario: tuple[float, float]) -> pd.DataFrame:
    filas = []
    ulat, ulon = centro_usuario
    for r in reportes:
        ubic = r.get("ubicacion") or {}
        lat = ubic.get("latitud")
        lon = ubic.get("longitud")
        if lat is None or lon is None:
            continue
        dist = distancia_metros(ulat, ulon, lat, lon)
        filas.append(
            {
                "id": r["id"],
                "categoria": r["categoria"],
                "descripcion": r["descripcion"],
                "estado": r.get("estado", "PENDIENTE"),
                "lat": lat,
                "lon": lon,
                "municipio": municipio_mas_cercano(lat, lon),
                "distancia_m": round(dist),
                "fecha": str(r.get("fechaCreacion", ""))[:16].replace("T", " "),
            }
        )
    return pd.DataFrame(filas)