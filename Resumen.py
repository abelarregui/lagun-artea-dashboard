import streamlit as st
from utils.data_loader import load_data
from utils.styles import inject_css, hero, footer, PAGE_CFG, RED, RED_DARK, GRAY, WHITE
from utils.charts import CFG, goals_bar, liga_line, cards_bar

st.set_page_config(page_title="Lagun Artea — Garínoain", **PAGE_CFG)
inject_css()

# ── Data ───────────────────────────────────────────────────────────────────
df_j, df_t = load_data()
if df_j is None or df_t is None:
    st.error("No se ha podido cargar el fichero de datos. Coloca el Excel en la carpeta `data/`.")
    st.stop()

st.session_state["df_jugadores"] = df_j
st.session_state["df_temporadas"] = df_t

# ── Header ─────────────────────────────────────────────────────────────────
col_hero, col_logo = st.columns([5, 1], gap="small")
with col_hero:
    hero("LAGUN ARTEA", "Liga Cidacos · Análisis Histórico · 1981 – actualidad")
with col_logo:
    st.image("assets/logo2.jpeg", width="stretch")

# ── KPIs ───────────────────────────────────────────────────────────────────
df_cidacos = df_t[df_t["torneo"] == "CIDACOS"]
df_cidacos_part = df_cidacos[df_cidacos["participa"] == "SI"]
temporadas_part = int(df_cidacos_part.shape[0])
jugadores_dist  = int(df_j["nombre_completo"].nunique())
total_goles     = int(df_j["total_goles"].sum())
total_tarjetas  = int(df_j["total_tarjetas"].sum())
titulos_liga    = int((df_t["campeon_liga"] == "LAGUN ARTEA").sum())
titulos_copa    = int((df_t["campeon_copa"] == "LAGUN ARTEA").sum())

# Records
ratio_goles     = round(total_goles / temporadas_part, 1) if temporadas_part else 0
ratio_tarjetas  = round(total_tarjetas / temporadas_part, 1) if temporadas_part else 0
goles_por_temp  = df_j.groupby("temporada")["total_goles"].sum()
best_season     = goles_por_temp.idxmax()
best_season_n   = int(goles_por_temp.max())

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Temporadas Cidacos",  temporadas_part)
k2.metric("Jugadores distintos", jugadores_dist)
k3.metric("Goles marcados",      f"{total_goles:,}")
k4.metric("Títulos de Liga",     titulos_liga)
k5.metric("Títulos de Copa",     titulos_copa)

st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

r1, r2, r3 = st.columns(3)
r1.metric("Ratio goles / temporada",    ratio_goles)
r2.metric("Ratio tarjetas / temporada", ratio_tarjetas)
r3.metric("Temporada más goles",        best_season, delta=f"{best_season_n} goles", delta_color="off")

st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

# ── Tabs ────────────────────────────────────────────────────────────────────
tab_goles, tab_historia = st.tabs(["Goles y disciplina", "Historia en liga"])

# ── Tab 1: Goles + Tarjetas ────────────────────────────────────────────────
with tab_goles:
    from utils.charts import hbar

    goals_season = (
        df_j.groupby("temporada")["total_goles"]
        .sum().reset_index().sort_values("temporada")
    )
    cards_season = (
        df_j.groupby("temporada")[["amarillas", "rojas"]]
        .sum().reset_index().sort_values("temporada")
    )
    top10 = (
        df_j.groupby("nombre_completo")["total_goles"]
        .sum().nlargest(10).reset_index().sort_values("total_goles")
    )

    def _short(name):
        p = str(name).split()
        return name if len(p) <= 3 else f"{p[0]} {p[-2]} {p[-1]}"

    top10["nombre_corto"] = top10["nombre_completo"].apply(_short)

    col_a, col_b = st.columns([3, 2], gap="medium")

    with col_a:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Goles por temporada</span>', unsafe_allow_html=True)
        st.plotly_chart(goals_bar(goals_season, height=260),
                        width="stretch", config=CFG)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Disciplina por temporada</span>', unsafe_allow_html=True)
        st.plotly_chart(cards_bar(cards_season, height=230),
                        width="stretch", config=CFG)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_b:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Top 10 goleadores históricos</span>',
                    unsafe_allow_html=True)
        n = len(top10)
        colors = [RED_DARK if i == n - 1 else RED for i in range(n)]
        st.plotly_chart(
            hbar(top10, y_col="nombre_corto", x_col="total_goles",
                 colors=colors, height=510, x_title="Goles"),
            width="stretch", config=CFG,
        )
        st.markdown('</div>', unsafe_allow_html=True)

# ── Tab 2: Liga history ────────────────────────────────────────────────────
with tab_historia:
    liga_data = (
        df_cidacos[df_cidacos["participa"] == "SI"]
        [["temporada", "posicion_liga", "campeon_liga"]]
        .dropna(subset=["posicion_liga"])
        .sort_values("temporada")
    )

    col_c, col_d = st.columns([3, 2], gap="medium")

    with col_c:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Clasificación en Liga Cidacos</span>',
                    unsafe_allow_html=True)
        st.plotly_chart(liga_line(liga_data, height=360),
                        width="stretch", config=CFG)
        st.markdown(
            f'<p style="font-size:0.72rem;color:{GRAY};margin-top:-6px;">'
            f'La estrella indica temporadas campeonas. Eje Y invertido: posición 1 es la mejor.</p>',
            unsafe_allow_html=True,
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col_d:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Temporadas campeonas de Liga</span>',
                    unsafe_allow_html=True)
        champ_seasons = df_t[df_t["campeon_liga"] == "LAGUN ARTEA"]["temporada"].sort_values()
        for s in champ_seasons:
            st.markdown(
                f'<div style="padding:6px 10px;margin-bottom:4px;'
                f'background:{RED};color:{WHITE};border-radius:4px;'
                f'font-size:0.82rem;font-weight:700;">{s}</div>',
                unsafe_allow_html=True,
            )
        st.markdown('</div>', unsafe_allow_html=True)

footer()
