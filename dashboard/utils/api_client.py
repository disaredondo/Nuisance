import os
import requests
import streamlit as st

API_URL = os.getenv("API_BASE_URL", "http://backend-java:8080")


def obtener_cabeceras_cliente() -> dict:
    headers = {}
    ip_cliente = st.context.headers.get("X-Forwarded-For") or st.context.headers.get("X-Real-IP")
    if ip_cliente:
        headers["X-Forwarded-For"] = ip_cliente.split(",")[0].strip()
    return headers


@st.cache_data(ttl=30)
def consultar_api(ruta: str):
    try:
        resp = requests.get(f"{API_URL}{ruta}", timeout=5)
        if resp.status_code == 200:
            return resp.json()
    except requests.RequestException:
        return None
    return None


def enviar_reporte(payload: dict) -> requests.Response:
    return requests.post(
        f"{API_URL}/reportes",
        json=payload,
        headers=obtener_cabeceras_cliente(),
        timeout=5,
    )