import os 
import time
import traceback

from analizador_zonas import calcular_zonas_calientes, guardar_y_verificar 
from tendencias import calcular_tendencias,guardar_tendencias
from clasificador import clasificar_y_guardar

INTERVALO_SEGUNDOS = int(os.getenv("ANALISIS_INTERVALO_SEG", "600"))

def ejecutar_ciclo():
    print(f"==== ORQUESTADOR ==== \n === INICIANDO CICLO DE ANALISIS ====")

    #ZONAS CALIENTES (DBSCAN)
    resultado_zonas = calcular_zonas_calientes() 
    guardar_y_verificar(resultado_zonas)
    print(
        f"==== ORQUESTADOR ====  1/3 Zonas calientes guardadas"
        f"(Detectadas = {resultado_zonas['resumen']['zonas_detectadas']}, "
    )
    resultado_tendencias = calcular_tendencias()
    guardar_tendencias(resultado_tendencias)
    print(
        f"[ORQUESTADOR] 2/3 Tendencias guardadas "
        f"(estado={resultado_tendencias['estado']}, anomalias={len(resultado_tendencias['anomalias'])})."

    )
    resultado_urgencia = clasificar_y_guardar()
    print(f"[ORQUESTADOR] 3/3 Urgencias guardadas ({resultado_urgencia['modo_ia']}): {resultado_urgencia['resumen_urgencia']}")

if __name__ == "__main__":
    print(f"[ORQUESTADOR] Worker iniciado. Intervalo: {INTERVALO_SEGUNDOS}s")
    while True:
        try:
            ejecutar_ciclo()
        except Exception as e:
            print(f"=== ORQUESTADOR === [ERROR] Fallo en el ciclo de análisis: {e}")
            traceback.print_exc()

        print(f"ORQUESTADOR === Esperando {INTERVALO_SEGUNDOS}s para el siguiente análisis...\n")
        time.sleep(INTERVALO_SEGUNDOS)