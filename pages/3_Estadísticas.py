"""Página de Rankings — máximos goleadores, más temporadas, más tarjetas."""
import streamlit as st
from utils.styles import inject_css, hero, footer, PAGE_CFG, RED, RED_DARK, GRAY, WHITE
from utils.charts import CFG, hbar, cards_hbar, timeline_plot, goals_timeline

st.set_page_config(page_title="Rankings · Lagun Artea", **PAGE_CFG)
inject_css()

# ── Data ───────────────────────────────────────────────────────────────────
if "df_jugadores" not in st.session_state:
    from utils.data_loader import load_data
    df_j, df_t = load_data()
    if df_j is None:
        st.error("No se pudo cargar el fichero de datos.")
        st.stop()
    st.session_state["df_jugadores"] = df_j
    st.session_state["df_temporadas"] = df_t

df_j = st.session_state["df_jugadores"]

# ── Header ─────────────────────────────────────────────────────────────────
col_hero, col_logo = st.columns([5, 1], gap="small")
with col_hero:
    hero("Rankings Históricos", "Mejores jugadores del club · 1981 – actualidad")
with col_logo:
    st.image("assets/logo2.jpeg", width="stretch")

# ── Helper ─────────────────────────────────────────────────────────────────
def _short(name: str) -> str:
    p = str(name).split()
    return name if len(p) <= 3 else f"{p[0]} {p[-2]} {p[-1]}"

TOP_N = 20

# ── Tabs ────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Máximos Goleadores",
    "Más Temporadas",
    "Más Tarjetas",
    "Trayectorias",
    "Goles por temporada",
])

# ─────────────────────────────────────────────────────────────────────────────
# Tab 1 — Goleadores
# ─────────────────────────────────────────────────────────────────────────────
_df = df_j[df_j["nombre_completo"].notna() & (df_j["nombre_completo"].str.strip() != "")]

with tab1:
    # Record: best individual season
    best_season_row = (
        _df.groupby(["nombre_completo", "temporada"])["total_goles"]
        .sum()
        .reset_index()
        .sort_values("total_goles", ascending=False)
        .iloc[0]
    )
    bsr_name  = best_season_row["nombre_completo"].title()
    bsr_temp  = best_season_row["temporada"]
    bsr_goles = int(best_season_row["total_goles"])
    st.markdown(
        f'<div class="callout" style="margin-bottom:16px;">'
        f'<strong>Máximo goleador en una temporada:</strong> &nbsp;'
        f'{bsr_name} &mdash; <strong>{bsr_goles} goles</strong> en {bsr_temp}</div>',
        unsafe_allow_html=True,
    )

    metrica_g = st.radio(
        "Ordenar por",
        ["Total goles", "Ratio goles / temporada"],
        horizontal=True,
        key="radio_goles",
    )
    usar_ratio_g = metrica_g == "Ratio goles / temporada"

    goles_agg = (
        _df.groupby("nombre_completo")
        .agg(total_goles=("total_goles", "sum"), temporadas=("temporada", "nunique"))
        .reset_index()
    )
    goles_agg["ratio_goles"] = (goles_agg["total_goles"] / goles_agg["temporadas"]).round(2)

    sort_col_g = "ratio_goles" if usar_ratio_g else "total_goles"
    x_title_g  = "Goles / temporada" if usar_ratio_g else "Goles"
    label_g    = "Ratio goles/temp." if usar_ratio_g else "Goles"

    ranking_goles = (
        goles_agg.sort_values(sort_col_g, ascending=False)
        .head(TOP_N)
        .reset_index(drop=True)
    )
    ranking_goles.index += 1
    ranking_goles["nombre_corto"] = ranking_goles["nombre_completo"].apply(_short)

    col_g, col_t = st.columns([3, 2], gap="medium")

    with col_g:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(
            f'<span class="section-label">Top 20 — {metrica_g}</span>',
            unsafe_allow_html=True,
        )
        plot_g = ranking_goles.sort_values(sort_col_g).tail(15)
        n = len(plot_g)
        colors_g = [RED_DARK if i == n - 1 else RED for i in range(n)]
        st.plotly_chart(
            hbar(plot_g, y_col="nombre_corto", x_col=sort_col_g,
                 colors=colors_g, height=420, x_title=x_title_g),
            width="stretch", config=CFG,
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col_t:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Clasificación completa</span>',
                    unsafe_allow_html=True)

        for i, row in ranking_goles.iterrows():
            medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f"{i}.")
            rank_color = RED if i <= 3 else "#333"
            val_main = row[sort_col_g]
            val_str  = f"{val_main:.2f}" if usar_ratio_g else str(int(val_main))
            ctx_str  = (
                f'<span style="color:{GRAY};font-weight:400;font-size:0.8rem;">'
                f'({int(row["total_goles"])} tot.)</span>'
                if usar_ratio_g else ""
            )
            st.markdown(
                f'<div style="display:flex;align-items:center;padding:7px 6px;'
                f'border-bottom:1px solid #F0F0F0;">'
                f'  <span style="width:32px;font-weight:800;color:{rank_color};'
                f'font-size:0.85rem;">{medal}</span>'
                f'  <span style="flex:1;font-size:0.83rem;color:#1C1C1C;">{row["nombre_completo"].title()}</span>'
                f'  <span style="font-weight:700;font-size:0.9rem;color:#1C1C1C;">'
                f'    {val_str} &nbsp;{ctx_str}'
                f'  </span>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Tab 2 — Más temporadas
# ─────────────────────────────────────────────────────────────────────────────
with tab2:
    ranking_temps = (
        _df.groupby("nombre_completo")["temporada"]
        .nunique()
        .reset_index()
        .rename(columns={"temporada": "temporadas"})
        .sort_values("temporadas", ascending=False)
        .head(TOP_N)
        .reset_index(drop=True)
    )
    ranking_temps.index += 1
    ranking_temps["nombre_corto"] = ranking_temps["nombre_completo"].apply(_short)

    # Also compute total_goles for these players for context
    goles_aux = _df.groupby("nombre_completo")["total_goles"].sum().reset_index()
    ranking_temps = ranking_temps.merge(goles_aux, on="nombre_completo", how="left")
    ranking_temps.index += 1  # merge resets index to 0-based; restore 1-based for medals

    col_tt, col_tv = st.columns([3, 2], gap="medium")

    with col_tt:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Top 20 — Más temporadas en el club</span>',
                    unsafe_allow_html=True)
        plot_t = ranking_temps.sort_values("temporadas").tail(15)
        nt = len(plot_t)
        colors_t = [RED_DARK if i == nt - 1 else RED for i in range(nt)]
        st.plotly_chart(
            hbar(plot_t, y_col="nombre_corto", x_col="temporadas",
                 colors=colors_t, height=420, x_title="Temporadas"),
            width="stretch", config=CFG,
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col_tv:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Clasificación completa</span>',
                    unsafe_allow_html=True)

        for i, row in ranking_temps.iterrows():
            medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f"{i}.")
            rank_color = RED if i <= 3 else "#333"
            goles_val = int(row["total_goles"]) if row["total_goles"] == row["total_goles"] else 0
            st.markdown(
                f'<div style="display:flex;align-items:center;padding:7px 6px;'
                f'border-bottom:1px solid #F0F0F0;">'
                f'  <span style="width:32px;font-weight:800;color:{rank_color};'
                f'font-size:0.85rem;">{medal}</span>'
                f'  <span style="flex:1;font-size:0.82rem;color:#1C1C1C;">{row["nombre_completo"].title()}</span>'
                f'  <span style="font-weight:700;font-size:0.88rem;color:#1C1C1C;white-space:nowrap;">'
                f'    {int(row["temporadas"])} temp. &nbsp;<span style="color:{GRAY};font-weight:400;">'
                f'({goles_val} goles)</span>'
                f'  </span>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Tab 3 — Más tarjetas
# ─────────────────────────────────────────────────────────────────────────────
with tab3:
    metrica_c = st.radio(
        "Ordenar por",
        ["Total tarjetas", "Ratio tarjetas / temporada"],
        horizontal=True,
        key="radio_tarjetas",
    )
    usar_ratio_c = metrica_c == "Ratio tarjetas / temporada"

    cards_agg = (
        _df.groupby("nombre_completo")
        .agg(
            amarillas=("amarillas", "sum"),
            rojas=("rojas", "sum"),
            total_tarjetas=("total_tarjetas", "sum"),
            temporadas=("temporada", "nunique"),
        )
        .reset_index()
    )
    cards_agg["ratio_tarjetas"]  = (cards_agg["total_tarjetas"] / cards_agg["temporadas"]).round(2)
    cards_agg["ratio_amarillas"] = (cards_agg["amarillas"] / cards_agg["temporadas"]).round(2)
    cards_agg["ratio_rojas"]     = (cards_agg["rojas"] / cards_agg["temporadas"]).round(2)

    sort_col_c = "ratio_tarjetas" if usar_ratio_c else "total_tarjetas"
    x_title_c  = "Tarjetas / temporada" if usar_ratio_c else "Tarjetas"

    ranking_cards = (
        cards_agg.sort_values(sort_col_c, ascending=False)
        .head(TOP_N)
        .reset_index(drop=True)
    )
    ranking_cards.index += 1
    ranking_cards["nombre_corto"] = ranking_cards["nombre_completo"].apply(_short)

    col_ct, col_cv = st.columns([3, 2], gap="medium")

    with col_ct:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(
            f'<span class="section-label">Top 20 — {metrica_c}</span>',
            unsafe_allow_html=True,
        )
        plot_c = ranking_cards.sort_values(sort_col_c).tail(15)

        if usar_ratio_c:
            # Drop raw totals first to avoid duplicate column names, then rename ratios
            plot_c_chart = (
                plot_c
                .drop(columns=["amarillas", "rojas"])
                .rename(columns={"ratio_amarillas": "amarillas", "ratio_rojas": "rojas"})
            )
            st.plotly_chart(
                cards_hbar(plot_c_chart, height=420),
                width="stretch", config=CFG,
            )
        else:
            st.plotly_chart(
                cards_hbar(plot_c, height=420),
                width="stretch", config=CFG,
            )
        st.markdown('</div>', unsafe_allow_html=True)

    with col_cv:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="section-label">Clasificación completa</span>',
                    unsafe_allow_html=True)

        for i, row in ranking_cards.iterrows():
            medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f"{i}.")
            rank_color = RED if i <= 3 else "#333"
            tot = row[sort_col_c]
            if usar_ratio_c:
                am      = row["ratio_amarillas"]
                ro      = row["ratio_rojas"]
                val_str = f"{tot:.2f}"
                sub_am  = f"{am:.2f}"
                sub_ro  = f"{ro:.2f}"
                ctx = f'<span style="color:{GRAY};font-weight:400;font-size:0.79rem;">({int(row["total_tarjetas"])} tot.)</span>'
            else:
                am      = row["amarillas"]
                ro      = row["rojas"]
                val_str = str(int(tot))
                sub_am  = str(int(am))
                sub_ro  = str(int(ro))
                ctx = ""
            st.markdown(
                f'<div style="display:flex;align-items:center;padding:7px 6px;'
                f'border-bottom:1px solid #F0F0F0;">'
                f'  <span style="width:32px;font-weight:800;color:{rank_color};'
                f'font-size:0.85rem;">{medal}</span>'
                f'  <span style="flex:1;font-size:0.82rem;color:#1C1C1C;">{row["nombre_completo"].title()}</span>'
                f'  <span style="font-weight:700;font-size:0.86rem;color:#1C1C1C;white-space:nowrap;">'
                f'    {val_str} &nbsp;'
                f'    <span style="color:#E8A020;font-size:0.8rem;">▪ {sub_am}</span>&nbsp;'
                f'    <span style="color:{RED_DARK};font-size:0.8rem;">▪ {sub_ro}</span>&nbsp;'
                f'    {ctx}'
                f'  </span>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Tab 4 — Trayectorias
# ─────────────────────────────────────────────────────────────────────────────
with tab4:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<span class="section-label">Filtros</span>', unsafe_allow_html=True)

    all_seasons = sorted(_df["temporada"].dropna().unique().tolist())

    fc1, fc2, fc3 = st.columns([1, 2, 2], gap="medium")
    with fc1:
        min_temps = st.slider(
            "Temporadas mínimas jugadas",
            min_value=1, max_value=10, value=1,
            help="Muestra solo jugadores con al menos N temporadas en el club.",
        )
    with fc2:
        temp_rango = st.select_slider(
            "Rango de temporadas",
            options=all_seasons,
            value=(all_seasons[0], all_seasons[-1]),
            key="tray_rango",
        )
    with fc3:
        sort_opt = st.radio(
            "Ordenar por",
            ["Primera temporada (cronológico)", "Más temporadas"],
            horizontal=True,
        )
    st.markdown('</div>', unsafe_allow_html=True)

    sort_key = "primera" if "cronológico" in sort_opt else "temporadas"

    # Apply season range filter first, then minimum seasons filter
    df_tray_base = _df[
        (_df["temporada"] >= temp_rango[0]) & (_df["temporada"] <= temp_rango[1]) &
        _df["nombre_completo"].notna() & (_df["nombre_completo"].str.strip() != "")
    ]
    counts = df_tray_base.groupby("nombre_completo")["temporada"].nunique()
    jugadores_validos = counts[counts >= min_temps].index
    df_tray = df_tray_base[df_tray_base["nombre_completo"].isin(jugadores_validos)]

    n_jugadores = len(jugadores_validos)
    chart_height = max(420, n_jugadores * 26)

    st.markdown(
        f'<p style="font-size:0.78rem;color:{GRAY};margin-bottom:8px;">'
        f'Mostrando <strong>{n_jugadores}</strong> jugadores con {min_temps}+ temporadas. '
        f'Cada punto es una temporada activa; las líneas conectan temporadas consecutivas.</p>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.plotly_chart(
        timeline_plot(df_tray, sort_by=sort_key, height=chart_height),
        width="stretch",
        config=CFG,
    )
    st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Tab 5 — Goles por temporada
# ─────────────────────────────────────────────────────────────────────────────
with tab5:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<span class="section-label">Filtros</span>', unsafe_allow_html=True)

    gc1, gc2, gc3 = st.columns([1, 2, 2], gap="medium")
    with gc1:
        gmin_temps = st.slider(
            "Temporadas mínimas jugadas",
            min_value=1, max_value=10, value=1,
            key="goles_min_temps",
        )
    with gc2:
        gtemp_rango = st.select_slider(
            "Rango de temporadas",
            options=all_seasons,
            value=(all_seasons[0], all_seasons[-1]),
            key="goles_rango",
        )
    with gc3:
        gsort_opt = st.radio(
            "Ordenar por",
            ["Primera temporada (cronológico)", "Más temporadas", "Más goles"],
            horizontal=True,
            key="goles_sort",
        )
    st.markdown('</div>', unsafe_allow_html=True)

    if "cronológico" in gsort_opt:
        gsort_key = "primera"
    elif "temporadas" in gsort_opt:
        gsort_key = "temporadas"
    else:
        gsort_key = "goles"

    gdf_base = _df[
        (_df["temporada"] >= gtemp_rango[0]) & (_df["temporada"] <= gtemp_rango[1]) &
        _df["nombre_completo"].notna() & (_df["nombre_completo"].str.strip() != "")
    ]
    gcounts = gdf_base.groupby("nombre_completo")["temporada"].nunique()
    gvalidos = gcounts[gcounts >= gmin_temps].index
    gdf = gdf_base[gdf_base["nombre_completo"].isin(gvalidos)]

    gn = len(gvalidos)
    gchart_height = max(420, gn * 26)

    st.markdown(
        f'<p style="font-size:0.78rem;color:{GRAY};margin-bottom:8px;">'
        f'Mostrando <strong>{gn}</strong> jugadores. '
        f'El tamaño y color de cada burbuja representa los goles marcados esa temporada. '
        f'Los puntos pequeños grises indican temporadas jugadas sin gol.</p>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.plotly_chart(
        goals_timeline(gdf, sort_by=gsort_key, height=gchart_height),
        width="stretch",
        config=CFG,
    )
    st.markdown('</div>', unsafe_allow_html=True)

footer()
