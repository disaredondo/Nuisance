import os
from abc import ABC, abstractmethod
from pathlib import Path
import requests
from psycopg.types.json import Json
from dotenv import load_dotenv
import db

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")


class ClasificadorTexto(ABC):
    @abstractmethod
    def clasificar(self, descripcion: str, categoria: str) -> str:
        pass


class ClasificadorReglas(ClasificadorTexto):
    PALABRAS_ALTA = {
        "desbordado", "peligro", "roto", "fuga", "insoportable",
        "madrugada", "cristales", "fuego", "bloqueando", "chispa",
        "caido", "humo", "explosion", "incendio", "accidente", "caida",
        "derrumbamiento", "dañado", "colapso", "destruido", "inundado",
        "anomalias","anomalo"
    }
    PALABRAS_MEDIA = {
        "sucio", "olor", "molesto", "ruido", "lleno", "averiado", "tarde",
        "atasco", "caravana", "problema", "desperfecto", "borde","contenedores"
    }

    def clasificar(self, descripcion: str, categoria: str) -> str:
        texto = (descripcion or "").lower()
        if any(palabra in texto for palabra in self.PALABRAS_ALTA):
            return "ALTA"
        if any(palabra in texto for palabra in self.PALABRAS_MEDIA):
            return "MEDIA"
        return "BAJA"

class ClasificadorLLM(ClasificadorTexto):
    def __init__(self, fallback: ClasificadorTexto):
        self.fallback = fallback
        self.api_key = os.getenv("LLM_API_KEY", "").strip()
        self.api_url = os.getenv("LLM_API_URL", "https://api.openai.com/v1/chat/completions")
        self.modelo = os.getenv("LLM_MODEL", "gpt-4o-mini")

    def clasificar(self, descripcion: str, categoria: str) -> str:
        if not self.api_key:
            return self.fallback.clasificar(descripcion, categoria)

        try:
            prompt = (
                f"Clasifica la urgencia de esta incidencia urbana ({categoria}) "
                f"respondiendo UNICAMENTE con una palabra: ALTA, MEDIA o BAJA.\n"
                f"Descripción: {descripcion}"
            )
            resp = requests.post(
                self.api_url,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.modelo,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 5,
                    "temperature": 0,
                },
                timeout=8,
            )
            resp.raise_for_status()
            etiqueta = resp.json()["choices"][0]["message"]["content"].strip().upper()
            if etiqueta in {"ALTA", "MEDIA", "BAJA"}:
                return etiqueta
        except Exception:
            pass  # Si falla la red, el timeout o la API, cae limpiamente a reglas

        return self.fallback.clasificar(descripcion, categoria)


def obtener_clasificador() -> ClasificadorTexto:
    reglas = ClasificadorReglas()
    modo = os.getenv("MODO_IA", "reglas").strip().lower()
    if modo == "llm":
        return ClasificadorLLM(fallback=reglas)
    return reglas


def clasificar_y_guardar() -> dict:
    df = db.cargar_reportes()
    clasificador = obtener_clasificador()
    modo_activo = os.getenv("MODO_IA", "reglas").strip().lower()

    conteo = {"ALTA": 0, "MEDIA": 0, "BAJA": 0}
    detalle_reportes = []

    for _, fila in df.iterrows():
        urgencia = clasificador.clasificar(fila["descripcion"], fila["categoria"])
        conteo[urgencia] += 1
        detalle_reportes.append({
            "reporte_id": int(fila["id"]),
            "categoria": fila["categoria"],
            "urgencia": urgencia,
        })

    resultado = {
        "modo_ia": modo_activo,
        "total_clasificados": len(detalle_reportes),
        "resumen_urgencia": conteo,
        "reportes": detalle_reportes,
    }

    with db.obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO analisis_resultados (tipo_analisis, datos_json)
                VALUES (%s, %s);
                """,
                ("CLASIFICACION_URGENCIA", Json(resultado)),
            )
        conn.commit()

    return resultado


if __name__ == "__main__":
    res = clasificar_y_guardar()
    print(f"Clasificación guardada ({res['modo_ia']}): {res['resumen_urgencia']}")