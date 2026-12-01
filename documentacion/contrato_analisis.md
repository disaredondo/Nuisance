# Contrato de Analisis — Zonas Calientes 

## 1. Territorio y centros de prueba (4 focos)

* **Zona 0 — Santa Coloma de Gramenet:** `latitud: 41.4515`, `longitud: 2.2081` (Dominante: `RUIDO`)
* **Zona 1 — Nudo C-58 (Cerdanyola - Ripollet):** `latitud: 41.4875`, `longitud: 2.1550` (Dominante: `BASURA`)
* **Zona 2 — Ronda de Dalt B-20 (Horta):** `latitud: 41.4345`, `longitud: 2.1480` (Dominante: `MOBILIARIO_ROTO`)
* **Zona 3 — Ronda Litoral B-10 (Sant Martí):** `latitud: 41.4185`, `longitud: 2.2225` (Dominante: `RUIDO`)

## 2. Estructura de datos_json (tipo_analisis = ZONAS_CALIENTES)
```json
{
  "tipo_analisis": "ZONAS_CALIENTES",
  "parametros_dbscan": {
    "eps_metros": 350,
    "min_samples": 15
  },
  "resumen": {
    "total_reportes_analizados": 400,
    "zonas_detectadas": 4,
    "reportes_ruido_aislados": 36
  },
  "zonas": [
    {
      "id": 0,
      "centro": {
        "latitud": 41.4515,
        "longitud": 2.2081
      },
      "numero_reportes": 98,
      "categoria_dominante": "RUIDO",
      "conteo_categorias": {
        "RUIDO": 62,
        "BASURA": 21,
        "MOBILIARIO_ROTO": 15
      }
    }
  ]
}