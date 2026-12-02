import streamlit as st

st.set_page_config(
    page_title="Nuisance · Monitor Vecinal",
    page_icon=":material/campaign:",
    layout="wide",
    menu_items={
        "About": "**Nuisance** — Sistema anónimo de reporte y detección temprana de incidencias vecinales.\n\nRepositorio: https://github.com/disaredondo/Nuisance"
    },
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.4rem; padding-bottom: 2rem; }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFDF9;
        border-color: #E2DDD0;
        border-radius: 12px;
    }
    .badge-alta {
        background-color: #FEE2E2; color: #991B1B; border: 1px solid #FCA5A5;
        padding: 2px 10px; border-radius: 999px; font-size: 0.76rem; font-weight: 700;
    }
    .badge-media {
        background-color: #FEF3C7; color: #92400E; border: 1px solid #FCD34D;
        padding: 2px 10px; border-radius: 999px; font-size: 0.76rem; font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

page = st.navigation(
    [
        st.Page(
            "pages/panel_urbano.py",
            title="Panel Urbano",
            icon=":material/map:",
            default=True,
        ),
        st.Page(
            "pages/nuevo_reporte.py",
            title="Nuevo Reporte",
            icon=":material/add_alert:",
        ),
    ],
    position="top",
)

col_titulo, col_gh, col_btn = st.columns([3.8, 1.1, 1.1], vertical_alignment="center")
with col_titulo:
    st.title(f":material/campaign: Nuisance · {page.title}", anchor=False)
    st.caption("Monitorización anónima y detección temprana de incidencias vecinales")

with col_gh:
    st.link_button(
        "GitHub",
        "https://github.com/disaredondo/Nuisance",
        icon=":material/code:",
        use_container_width=True,
    )

with col_btn:
    if st.button("Actualizar datos", icon=":material/refresh:", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

page.run()