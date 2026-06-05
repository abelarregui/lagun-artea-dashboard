"""Reusable Plotly chart builders for the Lagun Artea dashboard."""
import plotly.graph_objects as go
from utils.styles import (
    RED, RED_DARK, RED_MID, RED_PALE,
    YELLOW, GRAY, GRID, TEXT, WHITE,
)

# Plotly config — no toolbar, no scroll/pinch zoom (prevents accidental zoom on mobile scroll)
CFG = {"displayModeBar": False, "scrollZoom": False}


# ── Layout / axis helpers ──────────────────────────────────────────────────

def base_layout(**kw) -> dict:
    d = dict(
        plot_bgcolor=WHITE,
        paper_bgcolor=WHITE,
        font=dict(family="Arial, Helvetica, sans-serif", color=TEXT, size=12),
        margin=dict(l=8, r=8, t=10, b=8),
        hoverlabel=dict(bgcolor=WHITE, bordercolor=GRID, font_size=12),
        dragmode=False,  # disables drag-to-zoom; hover tooltips still work
    )
    d.update(kw)
    return d


def style_axes(fig, x: dict = None, y: dict = None) -> go.Figure:
    base = dict(gridcolor=GRID, linecolor=GRID, tickfont=dict(size=10))
    fig.update_xaxes(**{**base, **(x or {})})
    fig.update_yaxes(**{**base, **(y or {})})
    return fig


def empty_fig(height: int = 280, msg: str = "Sin datos disponibles") -> go.Figure:
    fig = go.Figure()
    fig.update_layout(**base_layout(height=height))
    fig.add_annotation(
        text=msg, xref="paper", yref="paper", x=0.5, y=0.5,
        showarrow=False, font=dict(color=GRAY, size=14),
    )
    return fig


# ── Chart builders ─────────────────────────────────────────────────────────

def goals_bar(data, x_col: str = "temporada", y_col: str = "total_goles",
              height: int = 280) -> go.Figure:
    """Vertical bar chart: goals per season."""
    if data.empty:
        return empty_fig(height)
    mx = data[y_col].max()
    colors = [RED_DARK if v == mx else RED for v in data[y_col]]
    fig = go.Figure(go.Bar(
        x=data[x_col], y=data[y_col],
        marker_color=colors, marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>Goles: %{y}<extra></extra>",
    ))
    fig.update_layout(**base_layout(height=height, bargap=0.25))
    style_axes(fig, x=dict(tickangle=-45, tickfont=dict(size=9)), y=dict(title="Goles"))
    return fig


def liga_line(data, height: int = 280) -> go.Figure:
    """Line chart: league position per season (y-axis inverted)."""
    if data.empty:
        return empty_fig(height)
    is_champ = data["campeon_liga"] == "LAGUN ARTEA"
    max_pos = int(data["posicion_liga"].max())
    fig = go.Figure()
    fig.add_hrect(y0=0.5, y1=1.5, fillcolor=RED_PALE, opacity=0.55, line_width=0)
    fig.add_trace(go.Scatter(
        x=data["temporada"], y=data["posicion_liga"],
        mode="lines+markers",
        line=dict(color=RED, width=2.5),
        marker=dict(
            size=[14 if c else 7 for c in is_champ],
            color=[RED_DARK if c else RED for c in is_champ],
            symbol=["star" if c else "circle" for c in is_champ],
            line=dict(color=WHITE, width=1.5),
        ),
        hovertemplate="<b>%{x}</b><br>Posición: %{y}ª<extra></extra>",
    ))
    fig.update_layout(**base_layout(height=height, showlegend=False))
    style_axes(
        fig,
        x=dict(tickangle=-45, tickfont=dict(size=9)),
        y=dict(title="Posición", autorange="reversed",
               range=[max_pos + 0.5, 0.5], dtick=1),
    )
    return fig


def cards_bar(data, height: int = 260) -> go.Figure:
    """Stacked bar: amarillas + rojas per season."""
    if data.empty:
        return empty_fig(height)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Amarillas", x=data["temporada"], y=data["amarillas"],
        marker_color=YELLOW, marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>Amarillas: %{y}<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        name="Rojas", x=data["temporada"], y=data["rojas"],
        marker_color=RED_DARK, marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>Rojas: %{y}<extra></extra>",
    ))
    fig.update_layout(**base_layout(
        height=height, barmode="stack", bargap=0.25,
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    xanchor="right", x=1, font=dict(size=10)),
    ))
    style_axes(fig, x=dict(tickangle=-45, tickfont=dict(size=9)), y=dict(title="Tarjetas"))
    return fig


def hbar(data, y_col: str, x_col: str, colors=None,
         height: int = 320, x_title: str = "") -> go.Figure:
    """Horizontal bar chart for rankings."""
    if data.empty:
        return empty_fig(height)
    vals = data[x_col]
    txt = [int(v) if v == int(v) else round(float(v), 1) for v in vals]
    fig = go.Figure(go.Bar(
        x=vals, y=data[y_col], orientation="h",
        marker_color=colors or [RED] * len(data),
        marker_line_width=0,
        text=txt, textposition="outside",
        textfont=dict(size=10, color=TEXT),
        hovertemplate=f"<b>%{{y}}</b><br>{x_title}: %{{x}}<extra></extra>",
    ))
    fig.update_layout(**base_layout(height=height, bargap=0.28))
    style_axes(
        fig,
        x=dict(title=x_title),
        y=dict(gridcolor="rgba(0,0,0,0)", linecolor="rgba(0,0,0,0)",
               tickfont=dict(size=9)),
    )
    return fig


def timeline_plot(df, sort_by: str = "primera", height: int = 800) -> go.Figure:
    """
    Dot-line timeline: x = season, y = player (one row per player).
    sort_by: "primera" (first season asc) | "temporadas" (most seasons first)
    """
    if df.empty:
        return empty_fig(height, "No hay datos para mostrar.")

    grp = (
        df[df["nombre_completo"].notna() & (df["nombre_completo"].str.strip() != "")]
        .groupby("nombre_completo")["temporada"]
        .apply(sorted)
        .to_dict()
    )
    if not grp:
        return empty_fig(height, "No hay datos para mostrar.")

    if sort_by == "temporadas":
        players = sorted(grp, key=lambda p: len(grp[p]), reverse=True)
    else:
        players = sorted(grp, key=lambda p: (grp[p][0], grp[p][-1]))

    n = len(players)
    # Seasons are strings like "2001-2002"; lexicographic sort == chronological
    all_seasons = sorted({s for seasons in grp.values() for s in seasons})

    # Use a numeric y-axis so range=[n-0.5, -0.5] works precisely (categorical ignores range).
    # players sorted ascending → index 0 = earliest. Reversed list maps to y positions:
    # y=0 → most recent player (bottom), y=n-1 → earliest player (top after inversion).
    player_to_y = {p: i for i, p in enumerate(reversed(players))}

    fig = go.Figure()
    for p in players:
        seasons = grp[p]
        label = p.title()
        n_s = len(seasons)
        y_val = player_to_y[p]
        fig.add_trace(go.Scatter(
            x=seasons,
            y=[y_val] * n_s,
            mode="markers+lines",
            line=dict(color=RED, width=1.6),
            marker=dict(
                color=RED_DARK,
                size=7,
                line=dict(color=WHITE, width=0.8),
            ),
            name=p,
            showlegend=False,
            hovertemplate=f"<b>{label}</b><br>Temporada: %{{x}}<br>{n_s} temporada{'s' if n_s != 1 else ''}<extra></extra>",
        ))

    fig.update_layout(
        **base_layout(height=height, showlegend=False, margin=dict(l=8, r=8, t=48, b=8)),
        yaxis=dict(
            tickmode="array",
            tickvals=list(range(n)),
            ticktext=[p.title() for p in reversed(players)],
            range=[n - 0.5, -0.5],   # linear → works correctly; inverted so earliest player is at top
            tickfont=dict(size=8),
            automargin=True,
            gridcolor=GRID,
            gridwidth=0.5,
            linecolor=GRID,
            showgrid=True,
        ),
        xaxis=dict(
            type="category",
            categoryorder="array",
            categoryarray=all_seasons,
            side="top",
            tickangle=-45,
            tickfont=dict(size=9),
            gridcolor=GRID,
            linecolor=GRID,
        ),
    )
    return fig


def goals_timeline(df, sort_by: str = "primera", height: int = 800) -> go.Figure:
    """
    Bubble chart: x = season, y = player (numeric), bubble size+color = goals that season.
    Players with 0 goals show as a tiny grey dot (presence indicator).
    sort_by: "primera" | "temporadas" | "goles"
    """
    df = df[df["nombre_completo"].notna() & (df["nombre_completo"].str.strip() != "")]
    if df.empty:
        return empty_fig(height, "No hay datos para mostrar.")

    # Goals per player per season
    goals_ps = (
        df.groupby(["nombre_completo", "temporada"])["total_goles"]
        .sum()
        .reset_index()
    )

    grp_seasons = df.groupby("nombre_completo")["temporada"].apply(sorted).to_dict()
    grp_goals   = df.groupby("nombre_completo")["total_goles"].sum().to_dict()

    if sort_by == "temporadas":
        players = sorted(grp_seasons, key=lambda p: len(grp_seasons[p]), reverse=True)
    elif sort_by == "goles":
        players = sorted(grp_seasons, key=lambda p: grp_goals.get(p, 0), reverse=True)
    else:
        players = sorted(grp_seasons, key=lambda p: (grp_seasons[p][0], grp_seasons[p][-1]))

    n = len(players)
    all_seasons = sorted({s for ss in grp_seasons.values() for s in ss})
    player_to_y = {p: i for i, p in enumerate(reversed(players))}

    max_goals = goals_ps["total_goles"].max() or 1

    # Separate zero-goal and scored rows for visual layering
    x_zero, y_zero = [], []
    x_score, y_score, sizes, colors, hover = [], [], [], [], []

    for _, row in goals_ps.iterrows():
        p = row["nombre_completo"]
        if p not in player_to_y:
            continue
        g = int(row["total_goles"])
        yv = player_to_y[p]
        if g == 0:
            x_zero.append(row["temporada"])
            y_zero.append(yv)
        else:
            x_score.append(row["temporada"])
            y_score.append(yv)
            sizes.append(5 + (g / max_goals) * 18)
            colors.append(g)
            hover.append(f"<b>{p.title()}</b><br>Temporada: {row['temporada']}<br>Goles: {g}")

    fig = go.Figure()

    # Zero-goal dots (small, grey — just presence)
    if x_zero:
        fig.add_trace(go.Scatter(
            x=x_zero, y=y_zero, mode="markers",
            marker=dict(size=4, color=GRID, line=dict(color="#CCCCCC", width=0.5)),
            hoverinfo="skip", showlegend=False,
        ))

    # Scored dots (sized + coloured by goals)
    if x_score:
        fig.add_trace(go.Scatter(
            x=x_score, y=y_score, mode="markers",
            marker=dict(
                size=sizes,
                color=colors,
                colorscale=[[0, RED_PALE], [0.25, RED_MID], [1, RED_DARK]],
                showscale=True,
                colorbar=dict(
                    title=dict(text="Goles", side="right"),
                    thickness=12, len=0.6, x=1.01,
                ),
                line=dict(color=WHITE, width=0.6),
            ),
            text=hover, hoverinfo="text", showlegend=False,
        ))

    fig.update_layout(
        **base_layout(height=height, showlegend=False, margin=dict(l=8, r=8, t=48, b=8)),
        yaxis=dict(
            tickmode="array",
            tickvals=list(range(n)),
            ticktext=[p.title() for p in reversed(players)],
            range=[n - 0.5, -0.5],
            tickfont=dict(size=8),
            automargin=True,
            gridcolor=GRID,
            gridwidth=0.5,
            linecolor=GRID,
            showgrid=True,
        ),
        xaxis=dict(
            type="category",
            categoryorder="array",
            categoryarray=all_seasons,
            side="top",
            tickangle=-45,
            tickfont=dict(size=9),
            gridcolor=GRID,
            linecolor=GRID,
        ),
    )
    return fig


def cards_hbar(data, height: int = 340) -> go.Figure:
    """Horizontal stacked bar: amarillas + rojas (for rankings)."""
    if data.empty:
        return empty_fig(height)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Amarillas", x=data["amarillas"], y=data["nombre_corto"],
        orientation="h", marker_color=YELLOW, marker_line_width=0,
        hovertemplate="<b>%{y}</b><br>Amarillas: %{x}<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        name="Rojas", x=data["rojas"], y=data["nombre_corto"],
        orientation="h", marker_color=RED_DARK, marker_line_width=0,
        hovertemplate="<b>%{y}</b><br>Rojas: %{x}<extra></extra>",
    ))
    fig.update_layout(**base_layout(
        height=height, barmode="stack",
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    xanchor="right", x=1, font=dict(size=10)),
    ))
    style_axes(
        fig,
        x=dict(title="Tarjetas"),
        y=dict(gridcolor="rgba(0,0,0,0)", linecolor="rgba(0,0,0,0)",
               tickfont=dict(size=9)),
    )
    return fig
