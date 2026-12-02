import requests
import streamlit as st

from utils.api_client import enviar_reporte
from utils.geo import MUNICIPIOS_REFERENCIA

ETIQUETAS_CATEGORIA = {
    "RUIDO": "Ruido",
    "BASURA": "Basura",
    "MOBILIARIO_ROTO": "Mobiliario roto",
}

col_izq, col_centro, col_der = st.columns([1, 2.2, 1])

with col_centro:
    with st.container(border=True):
        st.subheader("Comunicar una incidencia vecinal", anchor=False)
        st.caption(
            "Tu envío es anónimo. Para evitar abusos, existe un tiempo de espera entre reportes "
            "y un límite diario por conexión."
        )

        # Selectores reactivos fuera de st.form para actualizar campos al instante
        c_cat, c_zona = st.columns(2)
        categoria = c_cat.selectbox(
            "Tipo de incidencia",
            ["RUIDO", "BASURA", "MOBILIARIO_ROTO"],
            format_func=lambda c: ETIQUETAS_CATEGORIA.get(c, c),
        )
        municipio = c_zona.selectbox(
            "Municipio / Barrio de referencia",
            list(MUNICIPIOS_REFERENCIA.keys()),
        )
        lat_def, lon_def = MUNICIPIOS_REFERENCIA[municipio]

        with st.form("form_nuevo_reporte", clear_on_submit=True):
            descripcion = st.text_area(
                "Descripción breve (máx. 280 caracteres)",
                max_chars=280,
                placeholder="Ej.: Contenedores desbordados desde ayer por la noche frente al parque...",
            )

            c1, c2 = st.columns(2)
            latitud = c1.number_input("Latitud", value=lat_def, format="%.6f")
            longitud = c2.number_input("Longitud", value=lon_def, format="%.6f")

            st.markdown("**Detalles específicos**")
            en_horario_nocturno = False
            tipo_residuo = "Organico"
            contenedor_desbordado = False
            tipo_elemento = "Banco"
            peligro_inminente = False

            if categoria == "RUIDO":
                en_horario_nocturno = st.checkbox("Ocurre en horario nocturno (22:00 – 08:00)")
            elif categoria == "BASURA":
                tipo_residuo = st.selectbox(
                    "Tipo de residuo",
                    ["Organico", "Plastico", "Vidrio", "Papel", "Voluminosos"],
                )
                contenedor_desbordado = st.checkbox("El contenedor está desbordado")
            elif categoria == "MOBILIARIO_ROTO":
                tipo_elemento = st.selectbox(
                    "Elemento dañado",
                    ["Banco", "Farola", "Papelera", "Senal", "Acera"],
                )
                peligro_inminente = st.checkbox("Supone un peligro inminente para peatones")

            enviado = st.form_submit_button(
                "Enviar reporte ciudadano",
                type="primary",
                use_container_width=True,
            )

            if enviado:
                if not descripcion.strip():
                    st.warning("Por favor, escribe una breve descripción de la incidencia.")
                else:
                    payload = {
                        "categoria": categoria,
                        "descripcion": descripcion.strip(),
                        "latitud": latitud,
                        "longitud": longitud,
                        "enHorarioNocturno": en_horario_nocturno,
                        "tipoResiduo": tipo_residuo,
                        "contenedorDesbordado": contenedor_desbordado,
                        "tipoElemento": tipo_elemento,
                        "peligroInminente": peligro_inminente,
                    }
                    try:
                        resp = enviar_reporte(payload)
                        if resp.status_code in (200, 201):
                            st.success("Reporte registrado correctamente. ¡Gracias por colaborar con tu barrio!")
                            st.cache_data.clear()
                        elif resp.status_code == 429:
                            espera = resp.headers.get("Retry-After", "unos")
                            st.warning(f"{resp.text} (Vuelve a intentarlo en {espera} segundos).")
                        else:
                            st.error(f"No se pudo registrar el reporte: {resp.text}")
                    except requests.RequestException as e:
                        st.error(f"Error de conexión con la API de Java: {e}")