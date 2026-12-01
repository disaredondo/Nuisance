import math

ZONAS_REFERENCIA = [
    {"nombre": "Santa Coloma", "lat": 41.4515, "lon": 2.2081, "categoria_dominante": "RUIDO"},
    {"nombre": "Cerdanyola", "lat": 41.4875, "lon": 2.1550, "categoria_dominante": "BASURA"},
    {"nombre": "Horta", "lat": 41.4345, "lon": 2.1480, "categoria_dominante": "MOBILIARIO_ROTO"},
    {"nombre": "Sant Marti", "lat": 41.4185, "lon": 2.2225, "categoria_dominante": "RUIDO"},
]

RADIO_TIERRA_M = 6371000.0
UMBRAL_ASIGNACION_M = 1200.0  # Si está a más de 1,2 km de cualquier centro, es zona dispersa


def distancia_metros(lat1, lon1, lat2, lon2) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * RADIO_TIERRA_M * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def asignar_zona(lat: float, lon: float) -> str:
    mejor_zona = "Zona dispersa"
    menor_dist = float("inf")

    for z in ZONAS_REFERENCIA:
        d = distancia_metros(lat, lon, z["lat"], z["lon"])
        if d < menor_dist:
            menor_dist = d
            mejor_zona = z["nombre"]

    return mejor_zona if menor_dist <= UMBRAL_ASIGNACION_M else "Zona dispersa"