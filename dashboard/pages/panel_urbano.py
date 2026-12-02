import pandas as pd
import plotly.express as px
import pydeck as pdk
import streamlit as st

from utils.api_client import consultar_api
from utils.geo import MUNICIPIOS_REFERENCIA, distancia_metros, enriquecer_reportes

reportes_raw = consultar_api("/reportes") or []
zonas_data = consultar_api("/analisis/ZONAS_CALIENTES") or {}
tendencias_data = consultar_api("/analisis/TENDENCIAS_ANOMALIAS") or {}
urgencia_data = consultar_api("/analisis/CLASIFICACION_URGENCIA") or {}

# --- Barra de control superior ---
col_alcance, col_filtros = st.columns([3.5, 1], vertical_alignment="center")
with col_alcance:
    alcance = st.segmented_control(
        "Alcance",
        ["🌍 Vista Global", "📍 Mi Municipio / Zona"],
        default="🌍 Vista Global",
        label_visibility="collapsed",
    )
    if not alcance:
        alcance = "🌍 Vista Global"

with col_filtros:
    with st.popover("Filtros", icon=":material/tune:", use_container_width=True):
        cats_sel = st.pills(
            "Categorías",
            ["RUIDO", "BASURA", "MOBILIARIO_ROTO"],
            selection_mode="multi",
            help="Vacío = mostrar todas las categorías",
        )
        estados_sel = st.pills(
            "Estado",
            ["PENDIENTE", "EN_REVISION", "RESUELTO"],
            selection_mode="multi",
            help="Vacío = mostrar todos los estados",
        )

# Configuración de ubicación si el usuario elige "Mi Municipio / Zona"
es_local = alcance == "📍 Mi Municipio / Zona"
municipio_sel = "Santa Coloma de Gramenet"
radio_m = 1500

if es_local:
    with st.container(border=True):
        c_mun, c_rad, c_info = st.columns([2, 1.5, 2.5], vertical_alignment="center")
        municipio_sel = c_mun.selectbox(
            "Tu municipio o barrio de referencia",
            list(MUNICIPIOS_REFERENCIA.keys()),
        )
        radio_m = c_rad.select_slider(
            "Radio de búsqueda (metros)",
            options=[500, 1000, 1500, 3000, 5000],
            value=1500,
        )
        lat_u, lon_u = MUNICIPIOS_REFERENCIA[municipio_sel]
        c_info.caption(
            f"Mostrando incidencias a menos de **{radio_m} m** de **{municipio_sel}** "
            f"(`{lat_u:.4f}, {lon_u:.4f}`)."
        )
else:
    lat_u, lon_u = MUNICIPIOS_REFERENCIA["Santa Coloma de Gramenet"]

# Preparar y filtrar DataFrame
df = enriquecer_reportes(reportes_raw, (lat_u, lon_u))

if not df.empty:
    if cats_sel:
        df = df[df["categoria"].isin(cats_sel)]
    if estados_sel:
        df = df[df["estado"].isin(estados_sel)]
    if es_local:
        df = df[df["distancia_m"] <= radio_m].sort_values("distancia_m")

zonas_lista = zonas_data.get("zonas", [])
anomalias_lista = tendencias_data.get("anomalias", [])
resumen_urg = urgencia_data.get("resumen_urgencia", {})

if es_local:
    zonas_visibles = [
        z for z in zonas_lista
        if distancia_metros(lat_u, lon_u, z["centro"]["latitud"], z["centro"]["longitud"]) <= radio_m
    ]
    anomalias_visibles = [
        a for a in anomalias_lista
        if a["zona"].lower() in municipio_sel.lower() or municipio_sel.lower() in a["zona"].lower()
    ]
else:
    zonas_visibles = zonas_lista
    anomalias_visibles = anomalias_lista

# --- Fila 1: 4 Tarjetas KPI ---
k1, k2, k3, k4 = st.columns(4)
with k1:
    with st.container(border=True):
        st.metric(
            "Incidencias en tu radio" if es_local else "Reportes recientes",
            len(df),
            delta=f"Radio {radio_m} m" if es_local else "Últimos 200",
            delta_color="off",
        )
with k2:
    with st.container(border=True):
        st.metric(
            "Focos DBSCAN cercanos" if es_local else "Zonas calientes (DBSCAN)",
            len(zonas_visibles),
        )
with k3:
    with st.container(border=True):
        st.metric(
            "Alertas activas (z ≥ 2)",
            len(anomalias_visibles),
            delta="Pico semanal" if anomalias_visibles else "Estable",
            delta_color="inverse" if anomalias_visibles else "normal",
        )
with k4:
    with st.container(border=True):
        if es_local and not df.empty:
            top_cat = df["categoria"].mode()[0]
            st.metric("Problema nº 1 cerca", top_cat)
        else:
            st.metric("Urgencia ALTA (IA/Reglas)", resumen_urg.get("ALTA", 0))

# --- Fila 2: Mapa PyDeck (65%) + Alertas y Focos (35%) ---
col_mapa, col_alertas = st.columns([1.85, 1.15], gap="medium")

with col_mapa:
    with st.container(border=True):
        st.subheader(
            f"Mapa local · {municipio_sel}" if es_local else "Mapa metropolitano de incidencias",
            anchor=False,
        )
        if not df.empty:
            colores = {
                "RUIDO": [217, 56, 41, 210],          # Bermellón
                "BASURA": [217, 119, 6, 210],         # Ámbar ocre
                "MOBILIARIO_ROTO": [71, 85, 105, 210], # Pizarra
            }
            df_mapa = df.copy()
            df_mapa["color"] = df_mapa["categoria"].map(lambda c: colores.get(c, [120, 120, 120, 200]))

            capas = [
                pdk.Layer(
                    "ScatterplotLayer",
                    data=df_mapa,
                    get_position="[lon, lat]",
                    get_color="color",
                    get_radius=45,
                    pickable=True,
                )
            ]

            if zonas_visibles:
                df_zonas = pd.DataFrame(
                    [
                        {
                            "id": z["id"],
                            "lat": z["centro"]["latitud"],
                            "lon": z["centro"]["longitud"],
                            "reportes": z["numero_reportes"],
                            "categoria": z["categoria_dominante"],
                        }
                        for z in zonas_visibles
                    ]
                )
                capas.append(
                    pdk.Layer(
                        "ScatterplotLayer",
                        data=df_zonas,
                        get_position="[lon, lat]",
                        get_fill_color=[217, 56, 41, 40],
                        get_line_color=[217, 56, 41, 220],
                        stroked=True,
                        line_width_min_pixels=2,
                        get_radius=350,
                    )
                )

            if es_local:
                capas.append(
                    pdk.Layer(
                        "ScatterplotLayer",
                        data=pd.DataFrame([{"lat": lat_u, "lon": lon_u}]),
                        get_position="[lon, lat]",
                        get_fill_color=[37, 99, 235, 25],
                        get_line_color=[37, 99, 235, 180],
                        stroked=True,
                        line_width_min_pixels=2,
                        get_radius=radio_m,
                    )
                )

            vista = pdk.ViewState(
                latitude=lat_u if es_local else df_mapa["lat"].mean(),
                longitude=lon_u if es_local else df_mapa["lon"].mean(),
                zoom=13.5 if es_local else 11.2,
                pitch=25 if es_local else 0,
            )

            st.pydeck_chart(
                pdk.Deck(
                    map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
                    layers=capas,
                    initial_view_state=vista,
                    tooltip={"text": "{categoria} ({municipio})\n{descripcion}"},
                ),
                use_container_width=True,
            )
            st.caption("🔴 Ruido  ·  🟡 Basura  ·  ⚫ Mobiliario roto  ·  ⭕ Círculo rojo: foco DBSCAN (350 m)")
        else:
            st.info("No hay incidencias que coincidan con el filtro o radio seleccionado.")

with col_alertas:
    with st.container(border=True):
        st.subheader("Alertas de anomalías (z-score)", anchor=False)
        if anomalias_visibles:
            for a in anomalias_visibles:
                st.markdown(
                    f"""
                    <div style="background:#FEF2F2; border:1px solid #FECACA; border-radius:10px; padding:12px; margin-bottom:10px;">
                        <span class="badge-alta">ALERTA · z = {a['z_score']}</span>
                        <div style="font-weight:700; margin-top:6px; color:#1F1D1A;">{a['zona']} · {a['categoria']}</div>
                        <div style="font-size:0.88rem; color:#57534E; margin-top:2px;">
                            Esta semana: <b>{a['actual']}</b> reportes (media histórica: {a['media_historica']})
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.success("Sin picos anómalos detectados en esta vista.")

    with st.container(border=True):
        st.subheader("Focos calientes detectados", anchor=False)
        if zonas_visibles:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Foco": f"Zona #{z['id']}",
                            "Reportes": z["numero_reportes"],
                            "Dominante": z["categoria_dominante"],
                        }
                        for z in zonas_visibles
                    ]
                ),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.caption("No hay agrupaciones densas dentro de este filtro.")

# --- Fila 3: Gráfico de Urgencia + Tabla de Reportes ---
col_graf, col_tabla = st.columns([1, 2], gap="medium")

with col_graf:
    with st.container(border=True):
        st.subheader("Urgencia global", anchor=False)
        if resumen_urg:
            df_urg = pd.DataFrame([{"Urgencia": k, "Cantidad": v} for k, v in resumen_urg.items()])
            fig = px.pie(
                df_urg,
                names="Urgencia",
                values="Cantidad",
                hole=0.52,
                color="Urgencia",
                color_discrete_map={
                    "ALTA": "#D93829",
                    "MEDIA": "#D97706",
                    "BAJA": "#64748B",
                },
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=10, b=10, l=10, r=10),
                legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.caption("Sin datos de clasificación todavía.")

with col_tabla:
    with st.container(border=True):
        st.subheader(
            f"Reportes cercanos a {municipio_sel}" if es_local else "Últimos reportes registrados",
            anchor=False,
        )
        if not df.empty:
            cols_mostrar = ["id", "categoria", "municipio", "descripcion", "estado", "fecha"]
            renombres = {
                "id": "ID",
                "categoria": "Categoría",
                "municipio": "Zona",
                "descripcion": "Descripción",
                "estado": "Estado",
                "fecha": "Fecha",
            }
            if es_local:
                cols_mostrar.insert(1, "distancia_m")
                renombres["distancia_m"] = "Distancia (m)"

            st.dataframe(
                df[cols_mostrar].head(30).rename(columns=renombres),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.caption("No hay registros para mostrar.")