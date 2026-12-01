import os
from pathlib import Path
import pandas as pd
import psycopg
from dotenv import load_dotenv

# Carga el env de la carpeta raíz (GestionIncidencias/.env)
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


def obtener_conexion():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "reportes_db"),
        user="analisis_python",
        password=os.environ["PYTHON_DB_PASSWORD"],
    )


def cargar_reportes() -> pd.DataFrame:
    query = """
        SELECT id, categoria, descripcion, latitud, longitud, estado, fecha_creacion
        FROM reportes
        ORDER BY id;
    """
    with obtener_conexion() as conn:
        return pd.read_sql(query, conn)


def verificar_minimo_privilegio():
    pruebas = [
        ("UPDATE en reportes", "UPDATE reportes SET estado = 'RESUELTO' WHERE id = 1;"),
        ("SELECT en intentos_envio", "SELECT * FROM intentos_envio LIMIT 1;"),
    ]
    with obtener_conexion() as conn:
        for nombre, sql in pruebas:
            try:
                with conn.cursor() as cur:
                    cur.execute(sql)
                print(f"[FALLO SEGURIDAD] {nombre} se ejecutó y NO debería.")
            except psycopg.errors.InsufficientPrivilege as e:
                conn.rollback()
                print(f"[OK BLOQUEADO] {nombre} -> {str(e).splitlines()[0]}")


if __name__ == "__main__":
    df = cargar_reportes()
    print(f"Total de reportes cargados en DataFrame: {len(df)}")
    print(df.head(5))
    print("\n--- Verificando aislamiento de permisos ---")
    verificar_minimo_privilegio()