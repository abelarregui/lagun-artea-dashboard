"""Página de Jugadores — búsqueda individual + ficha estadística."""
import streamlit as st
from utils.styles import inject_css, hero, footer, PAGE_CFG, RED, RED_DARK, GRAY, WHITE
from utils.charts import CFG, goals_bar, cards_bar

st.set_page_config(page_title="Jugadores · Lagun Artea", **PAGE_CFG)
inject_css()

# ── Data ───────────────────────────────────────────────────────────────────
if "df_jugadores" not in st.session_state or "df_temporadas" not in st.session_state:
    from utils.data_loader import load_data
    df_j, df_t = load_data()
    if df_j is None:
        st.error("No se pudo cargar el fichero de datos.")
        st.stop()
    st.session_state["df_jugadores"] = df_j
    st.session_state["df_temporadas"] = df_t

df_j = st.session_state["df_jugadores"]
df_t = st.session_state["df_temporadas"]

# ── Header ─────────────────────────────────────────────────────────────────
col_hero, col_logo = st.columns([5, 1], gap="small")
with col_hero:
    hero("Jugadores", "Búsqueda y ficha individual · 1981 – actualidad")
with col_logo:
    st.image("assets/logo2.jpeg", width="stretch")

# ── Selector de jugador ─────────────────────────────────────────────────────
jugadores_sorted = ["— Selecciona un jugador —"] + sorted(
    df_j["nombre_completo"]
    .dropna()
    .loc[lambda s: s.str.strip() != ""]
    .unique()
    .tolist()
)

st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<span class="section-label">Búsqueda</span>', unsafe_allow_html=True)
player = st.selectbox(
    "Escribe o selecciona el nombre del jugador",
    jugadores_sorted,
    index=0,
    help="Puedes escribir parte del nombre para filtrar la lista.",
    label_visibility="collapsed",
)
st.markdown('</div>', unsafe_allow_html=True)

if player == "— Selecciona un jugador —":
    st.markdown(
        f'<div class="callout" style="margin-top:8px;">'
        f'Selecciona un jugador de la lista para ver su ficha completa.</div>',
        unsafe_allow_html=True,
    )
    footer()
    st.stop()

# ── Datos del jugador ──────────────────────────────────────────────────────
df_p = df_j[df_j["nombre_completo"] == player].copy()
temporadas_jugador = sorted(df_p["temporada"].unique())

# Títulos: cruce con temporadas ganadoras
winning_liga = set(df_t[df_t["campeon_liga"] == "LAGUN ARTEA"]["temporada"])
winning_copa = set(df_t[df_t["campeon_copa"] == "LAGUN ARTEA"]["temporada"])
titulos_liga   = sum(1 for t in temporadas_jugador if t in winning_liga)
titulos_copa   = sum(1 for t in temporadas_jugador if t in winning_copa)

temporadas_n   = len(temporadas_jugador)
total_goles    = int(df_p["total_goles"].sum())
goles_liga     = int(df_p["goles_liga"].sum())
goles_copa     = int(df_p["goles_copa"].sum())
amarillas      = int(df_p["amarillas"].sum())
rojas          = int(df_p["rojas"].sum())
total_tarjetas = int(df_p["total_tarjetas"].sum())
ratio_goles    = round(total_goles / temporadas_n, 2) if temporadas_n else 0
ratio_tarjetas = round(total_tarjetas / temporadas_n, 2) if temporadas_n else 0

primera_temp   = temporadas_jugador[0] if temporadas_jugador else "—"
ultima_temp    = temporadas_jugador[-1] if temporadas_jugador else "—"

# ── Player hero card ───────────────────────────────────────────────────────
st.markdown(
    f'<div class="player-hero">'
    f'  <h2>{player.title()}</h2>'
    f'  <div class="player-hero-sub">'
    f'    {primera_temp} &nbsp;·&nbsp; {ultima_temp}'
    f'    &nbsp;&nbsp;|&nbsp;&nbsp; {temporadas_n} temporada{"s" if temporadas_n != 1 else ""}'
    f'  </div>'
    f'</div>',
    unsafe_allow_html=True,
)

# ── KPIs jugador ───────────────────────────────────────────────────────────
k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Temporadas",    temporadas_n)
k2.metric("Goles totales", total_goles)
k3.metric("Goles Liga",    goles_liga)
k4.metric("Goles Copa",    goles_copa)
k5.metric("Amarillas",     amarillas)
k6.metric("Rojas",         rojas)

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
r1, r2 = st.columns(2)
r1.metric("Ratio goles / temporada",    ratio_goles)
r2.metric("Ratio tarjetas / temporada", ratio_tarjetas)

if titulos_liga > 0 or titulos_copa > 0:
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    badge_liga = (
        f'<span style="background:{RED};color:{WHITE};padding:5px 14px;border-radius:20px;'
        f'font-size:0.78rem;font-weight:700;margin-right:8px;">'
        f'🏆 {titulos_liga} Liga{"s" if titulos_liga != 1 else ""}</span>'
    ) if titulos_liga else ""
    badge_copa = (
        f'<span style="background:{RED_DARK};color:{WHITE};padding:5px 14px;border-radius:20px;'
        f'font-size:0.78rem;font-weight:700;">'
        f'🏆 {titulos_copa} Copa{"s" if titulos_copa != 1 else ""}</span>'
    ) if titulos_copa else ""
    st.markdown(
        f'<div style="margin-bottom:4px;">{badge_liga}{badge_copa}</div>',
        unsafe_allow_html=True,
    )

st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

# ── Gráficos del jugador ───────────────────────────────────────────────────
tab_evol, tab_temp = st.tabs(["Evolución estadística", "Detalle por temporada"])

with tab_evol:
    # Goals per season
    goals_by_s = (
        df_p.groupby("temporada")["total_goles"]
        .sum().reset_index().sort_values("temporada")
    )
    # Cards per season
    cards_by_s = (
        df_p.groupby("temporada")[["amarillas", "rojas"]]
        .sum().reset_index().sort_values("temporada")
    )

    col_a, col_b = st.columns(2, gap="medium")

    with col_a:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Goles por temporada</span>',
                    unsafe_allow_html=True)
        if goals_by_s["total_goles"].sum() == 0:
            st.markdown(
                '<div class="callout">No hay goles registrados para este jugador.</div>',
                unsafe_allow_html=True,
            )
        else:
            st.plotly_chart(
                goals_bar(goals_by_s, height=280),
                width="stretch", config=CFG,
            )
        st.markdown('</div>', unsafe_allow_html=True)

    with col_b:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Tarjetas por temporada</span>',
                    unsafe_allow_html=True)
        if cards_by_s[["amarillas", "rojas"]].sum().sum() == 0:
            st.markdown(
                '<div class="callout">No hay tarjetas registradas para este jugador.</div>',
                unsafe_allow_html=True,
            )
        else:
            st.plotly_chart(
                cards_bar(cards_by_s, height=280),
                width="stretch", config=CFG,
            )
        st.markdown('</div>', unsafe_allow_html=True)

    # Liga position in seasons the player was active
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<span class="section-label">Clasificación del equipo en sus temporadas</span>',
                unsafe_allow_html=True)

    liga_en_temp = (
        df_t[df_t["temporada"].isin(temporadas_jugador)]
        [["temporada", "posicion_liga", "campeon_liga"]]
        .dropna(subset=["posicion_liga"])
        .sort_values("temporada")
    )
    from utils.charts import liga_line
    st.plotly_chart(
        liga_line(liga_en_temp, height=240),
        width="stretch", config=CFG,
    )
    st.markdown(
        f'<p style="font-size:0.72rem;color:{GRAY};margin-top:-6px;">'
        f'Posición del equipo en liga durante las temporadas en que {player.split()[0].title()} estuvo en la plantilla.</p>',
        unsafe_allow_html=True,
    )
    st.markdown('</div>', unsafe_allow_html=True)

with tab_temp:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<span class="section-label">Estadísticas por temporada</span>',
                unsafe_allow_html=True)

    tabla = df_p[[
        "temporada", "num_camiseta", "goles_liga", "goles_copa",
        "total_goles", "amarillas", "rojas", "total_tarjetas",
    ]].sort_values("temporada", ascending=False).copy()

    # Merge liga position
    tabla = tabla.merge(
        df_t[["temporada", "posicion_liga", "campeon_liga"]]
        .rename(columns={"posicion_liga": "pos_liga", "campeon_liga": "campeon"}),
        on="temporada", how="left",
    )
    tabla["pos_liga"] = tabla["pos_liga"].apply(lambda x: str(int(x)) if x == x else "—")
    tabla["campeon"] = tabla["campeon"].apply(
        lambda v: "🏆" if str(v).upper() == "LAGUN ARTEA" else ""
    )

    tabla.columns = [
        "Temporada", "Camiseta", "Goles Liga", "Goles Copa",
        "Total Goles", "Amarillas", "Rojas", "Total Tarjetas",
        "Pos. Liga", "Campeón",
    ]

    def _int_or_dash(v):
        try:
            return str(int(v)) if v == v else "—"
        except (TypeError, ValueError):
            return "—"

    for col in ["Goles Liga", "Goles Copa", "Total Goles", "Amarillas", "Rojas", "Total Tarjetas"]:
        tabla[col] = tabla[col].apply(_int_or_dash)

    st.dataframe(tabla, hide_index=True, width="stretch", height=360)
    st.markdown('</div>', unsafe_allow_html=True)

footer()
