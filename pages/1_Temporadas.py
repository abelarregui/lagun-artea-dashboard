"""Página de Competición — filtro por torneo y temporada, historial de Lagun Artea."""
import streamlit as st
from utils.styles import inject_css, hero, footer, PAGE_CFG, RED, RED_DARK, GRAY, WHITE, GRID
from utils.charts import CFG, liga_line, goals_bar, cards_bar, empty_fig

st.set_page_config(page_title="Competición · Lagun Artea", **PAGE_CFG)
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
    hero("Competición", "Historial por torneo y temporada · 1981 – actualidad")
with col_logo:
    st.image("assets/logo2.jpeg", width="stretch")

# ── Filtros ────────────────────────────────────────────────────────────────
torneos_disp = sorted(df_t["torneo"].dropna().unique())
temporadas_todas = sorted(df_t["temporada"].dropna().unique())

with st.container():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<span class="section-label">Filtros</span>', unsafe_allow_html=True)

    fcol1, fcol2 = st.columns([1, 2], gap="medium")

    with fcol1:
        torneo_sel = st.selectbox(
            "Competición",
            ["Todas"] + torneos_disp,
            help="Filtra por torneo / liga",
        )

    with fcol2:
        temp_rango = st.select_slider(
            "Rango de temporadas",
            options=temporadas_todas,
            value=(temporadas_todas[0], temporadas_todas[-1]),
        )

    st.markdown('</div>', unsafe_allow_html=True)

# ── Aplicar filtros ────────────────────────────────────────────────────────
mask = (df_t["temporada"] >= temp_rango[0]) & (df_t["temporada"] <= temp_rango[1])
if torneo_sel != "Todas":
    mask &= df_t["torneo"] == torneo_sel

df_filt = df_t[mask].copy()
df_filt_part = df_filt[df_filt["participa"] == "SI"]

# Jugadores en el mismo rango temporal
mask_j = (df_j["temporada"] >= temp_rango[0]) & (df_j["temporada"] <= temp_rango[1])
df_j_filt = df_j[mask_j]

if df_filt.empty:
    st.info("No hay datos para los filtros seleccionados.")
    st.stop()

# ── KPIs ───────────────────────────────────────────────────────────────────
temporadas_n   = len(df_filt_part)
titulos_liga   = int((df_filt_part["campeon_liga"] == "LAGUN ARTEA").sum())
titulos_copa   = int((df_filt_part["campeon_copa"] == "LAGUN ARTEA").sum())
pos_numericas  = df_filt_part["posicion_liga"].dropna()
mejor_pos      = int(pos_numericas.min()) if not pos_numericas.empty else "—"
media_pos      = round(pos_numericas.mean(), 1) if not pos_numericas.empty else "—"
total_goles    = int(df_j_filt["total_goles"].sum())

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Temporadas",     temporadas_n)
k2.metric("Títulos Liga",   titulos_liga)
k3.metric("Títulos Copa",   titulos_copa)
k4.metric("Mejor posición", mejor_pos)
k5.metric("Pos. media",     media_pos)
k6.metric("Goles marcados", f"{total_goles:,}")

st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

# ── Tabs ────────────────────────────────────────────────────────────────────
tab_liga, tab_goles, tab_palma, tab_tabla = st.tabs([
    "Clasificación Liga", "Goles y disciplina", "Palmarés", "Resultados temporada a temporada",
])

# ── Tab 1: Liga position ───────────────────────────────────────────────────
with tab_liga:
    liga_data = (
        df_filt_part[["temporada", "posicion_liga", "campeon_liga"]]
        .dropna(subset=["posicion_liga"])
        .sort_values("temporada")
    )
    col_a, col_b = st.columns([3, 2], gap="medium")
    with col_a:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Posición en Liga</span>', unsafe_allow_html=True)
        st.plotly_chart(liga_line(liga_data, height=340),
                        width="stretch", config=CFG)
        st.markdown(
            f'<p style="font-size:0.72rem;color:{GRAY};margin-top:-6px;">'
            f'Eje Y invertido — posición 1 es la mejor. La estrella marca temporadas campeonas.</p>',
            unsafe_allow_html=True,
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col_b:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Copa — posición por temporada</span>',
                    unsafe_allow_html=True)
        copa_data = (
            df_filt_part[["temporada", "posicion_copa", "campeon_copa"]]
            .dropna(subset=["posicion_copa"])
            .sort_values("temporada")
        )
        if copa_data.empty:
            st.markdown(
                f'<div class="callout">No hay datos de Copa para el periodo seleccionado.</div>',
                unsafe_allow_html=True,
            )
        else:
            import plotly.graph_objects as go
            from utils.charts import base_layout, style_axes
            is_cop_champ = copa_data["campeon_copa"] == "LAGUN ARTEA"
            max_cop = int(copa_data["posicion_copa"].max())
            fig_cop = go.Figure()
            fig_cop.add_trace(go.Scatter(
                x=copa_data["temporada"], y=copa_data["posicion_copa"],
                mode="lines+markers",
                line=dict(color="#E8A020", width=2),
                marker=dict(
                    size=[12 if c else 6 for c in is_cop_champ],
                    color=[RED_DARK if c else "#E8A020" for c in is_cop_champ],
                    symbol=["star" if c else "circle" for c in is_cop_champ],
                    line=dict(color=WHITE, width=1.2),
                ),
                hovertemplate="<b>%{x}</b><br>Posición Copa: %{y}ª<extra></extra>",
            ))
            fig_cop.update_layout(**base_layout(height=320, showlegend=False))
            style_axes(
                fig_cop,
                x=dict(tickangle=-45, tickfont=dict(size=9)),
                y=dict(title="Posición", autorange="reversed",
                       range=[max_cop + 0.5, 0.5], dtick=1),
            )
            st.plotly_chart(fig_cop, width="stretch", config=CFG)
        st.markdown('</div>', unsafe_allow_html=True)

# ── Tab 2: Goles + Tarjetas ───────────────────────────────────────────────
with tab_goles:
    goals_by_s = (
        df_j_filt.groupby("temporada")["total_goles"]
        .sum().reset_index().sort_values("temporada")
    )
    cards_by_s = (
        df_j_filt.groupby("temporada")[["amarillas", "rojas"]]
        .sum().reset_index().sort_values("temporada")
    )

    col_c, col_d = st.columns(2, gap="medium")
    with col_c:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Goles por temporada</span>', unsafe_allow_html=True)
        st.plotly_chart(goals_bar(goals_by_s, height=300),
                        width="stretch", config=CFG)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_d:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Tarjetas por temporada</span>', unsafe_allow_html=True)
        st.plotly_chart(cards_bar(cards_by_s, height=300),
                        width="stretch", config=CFG)
        st.markdown('</div>', unsafe_allow_html=True)

# ── Tab 3: Palmarés ───────────────────────────────────────────────────────
with tab_palma:
    liga_camp = df_filt[df_filt["campeon_liga"] == "LAGUN ARTEA"]["temporada"].sort_values()
    copa_camp = df_filt[df_filt["campeon_copa"] == "LAGUN ARTEA"]["temporada"].sort_values()

    col_e, col_f = st.columns(2, gap="medium")
    with col_e:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(
            f'<span class="section-label">Liga — {len(liga_camp)} título(s)</span>',
            unsafe_allow_html=True,
        )
        if liga_camp.empty:
            st.markdown('<div class="callout">Sin títulos en el periodo seleccionado.</div>',
                        unsafe_allow_html=True)
        else:
            for s in liga_camp:
                st.markdown(
                    f'<div style="padding:7px 12px;margin-bottom:5px;background:{RED};'
                    f'color:{WHITE};border-radius:4px;font-size:0.84rem;font-weight:700;">'
                    f'Liga {s}</div>',
                    unsafe_allow_html=True,
                )
        st.markdown('</div>', unsafe_allow_html=True)

    with col_f:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(
            f'<span class="section-label">Copa — {len(copa_camp)} título(s)</span>',
            unsafe_allow_html=True,
        )
        if copa_camp.empty:
            st.markdown('<div class="callout">Sin títulos de Copa en el periodo seleccionado.</div>',
                        unsafe_allow_html=True)
        else:
            for s in copa_camp:
                st.markdown(
                    f'<div style="padding:7px 12px;margin-bottom:5px;background:{RED_DARK};'
                    f'color:{WHITE};border-radius:4px;font-size:0.84rem;font-weight:700;">'
                    f'Copa {s}</div>',
                    unsafe_allow_html=True,
                )
        st.markdown('</div>', unsafe_allow_html=True)

# ── Tab 4: Tabla detallada ────────────────────────────────────────────────
with tab_tabla:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<span class="section-label">Resultados temporada a temporada</span>',
                unsafe_allow_html=True)

    tabla = df_filt_part[[
        "temporada", "torneo", "posicion_liga", "campeon_liga",
        "posicion_copa", "campeon_copa",
    ]].sort_values("temporada", ascending=False).copy()

    tabla.columns = [
        "Temporada", "Torneo", "Pos. Liga", "Campeón Liga",
        "Pos. Copa", "Campeón Copa",
    ]
    tabla["Pos. Liga"] = tabla["Pos. Liga"].apply(
        lambda x: str(int(x)) if x == x else "—"
    )
    tabla["Pos. Copa"] = tabla["Pos. Copa"].apply(
        lambda x: str(int(x)) if x == x else "—"
    )
    # Mark Lagun Artea wins visually
    def _mark(val, campo):
        return f"🏆 {val}" if str(val).upper() == "LAGUN ARTEA" else str(val)

    tabla["Campeón Liga"] = tabla["Campeón Liga"].apply(
        lambda v: ("🏆 " if str(v).upper() == "LAGUN ARTEA" else "") + str(v).title()
    )
    tabla["Campeón Copa"] = tabla["Campeón Copa"].apply(
        lambda v: ("🏆 " if str(v).upper() == "LAGUN ARTEA" else "") + str(v).title()
    )

    st.dataframe(
        tabla,
        hide_index=True,
        width="stretch",
        height=420,
    )
    st.markdown('</div>', unsafe_allow_html=True)

footer()
