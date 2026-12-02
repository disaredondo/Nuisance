import os
import random
import requests
random.seed(666)

API_URL = os.environ.get("API_URL", "http://localhost:8080/reportes")   
ZONAS = [
    {"nombre": "Santa Coloma", "lat": 41.4515, "lon": 2.2081, "categoria_dominante": "RUIDO"},
    {"nombre": "Cerdanyola", "lat": 41.4875, "lon": 2.1550, "categoria_dominante": "BASURA"},
    {"nombre": "Horta", "lat": 41.4345, "lon": 2.1480, "categoria_dominante": "MOBILIARIO_ROTO"},
    {"nombre": "Sant Marti", "lat": 41.4185, "lon": 2.2225, "categoria_dominante": "RUIDO"},
]


def construir_payload(lat, lon, nombre_zona, categoria_dominante=None, idx=0):
    if categoria_dominante and random.random() < 0.70:
        categoria = categoria_dominante
    else:
        categoria = random.choice(["RUIDO", "BASURA", "MOBILIARIO_ROTO"])

    payload = {
        "categoria": categoria,
        "descripcion": f"Incidencia #{idx} de {categoria.lower()} en {nombre_zona}",
        "latitud": round(lat, 6),
        "longitud": round(lon, 6),
    }

    if categoria == "RUIDO":
        payload["enHorarioNocturno"] = random.choice([True, False])
    elif categoria == "BASURA":
        payload["tipoResiduo"] = random.choice(["Organico", "Plastico", "Papel", "Vidrio"])
        payload["contenedorDesbordado"] = random.choice([True, False])
    elif categoria == "MOBILIARIO_ROTO":
        payload["tipoElemento"] = random.choice(["Banco", "Farola", "Papelera", "Señal"])
        payload["peligroInminente"] = random.choice([True, False])

    return payload


def poblar_via_api(total_zonas=360, total_ruido=40):
    enviados_ok = 0
    rechazados = 0
    contador_ip = 1

    # 1. Generar reportes agrupados alrededor de los 4 centros
    print(f"Enviando {total_zonas} reportes agrupados en las 4 zonas...")
    for i in range(total_zonas):
        zona = random.choice(ZONAS)
        lat = zona["lat"] + random.uniform(-0.0025, 0.0025)
        lon = zona["lon"] + random.uniform(-0.0025, 0.0025)
        payload = construir_payload(lat, lon, zona["nombre"], zona["categoria_dominante"], i)

        ip_falsa = f"10.0.{contador_ip // 250}.{(contador_ip % 250) + 1}"
        contador_ip += 1

        resp = requests.post(API_URL, json=payload, headers={"X-Forwarded-For": ip_falsa})
        if resp.status_code in (200, 201):
            enviados_ok += 1
        else:
            rechazados += 1
            if rechazados <= 5:
                print(f"Rechazo ({resp.status_code}): {resp.text}")

    # 2. Generar reportes dispersos (ruido para que DBSCAN los etiquete como -1)
    print(f"Enviando {total_ruido} reportes aislados (ruido espacial)...")
    for j in range(total_ruido):
        lat = random.uniform(41.4100, 41.5000)
        lon = random.uniform(2.1300, 2.2400)
        payload = construir_payload(lat, lon, "Zona dispersa", None, total_zonas + j)

        ip_falsa = f"10.1.{contador_ip // 250}.{(contador_ip % 250) + 1}"
        contador_ip += 1

        resp = requests.post(API_URL, json=payload, headers={"X-Forwarded-For": ip_falsa})
        if resp.status_code in (200, 201):
            enviados_ok += 1
        else:
            rechazados += 1

    print(f"Finalizado -> Guardados OK: {enviados_ok} | Rechazados: {rechazados}")


if __name__ == "__main__":
    poblar_via_api()