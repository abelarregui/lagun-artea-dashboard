"""Página de información — colaboradores del proyecto."""
import streamlit as st
from utils.styles import inject_css, hero, footer, PAGE_CFG, RED, RED_DARK, RED_PALE, GRAY, GRAY_LT, WHITE, GRID, TEXT

st.set_page_config(page_title="Información · Lagun Artea", **PAGE_CFG)
inject_css()

col_hero, col_logo = st.columns([5, 1], gap="small")
with col_hero:
    hero("Información", "Colaboradores y agradecimientos · datos desde 1981")
with col_logo:
    st.image("assets/logo1.jpeg", width="stretch")

# ── Introducción ───────────────────────────────────────────────────────────────
st.markdown(
    f'<div class="callout">'
    f'Este dashboard ha sido posible gracias a la recopilación histórica de datos '
    f'realizada por jugadores, exjugadores y aficionados del Club Lagun Artea de Garínoain. '
    f'A todos ellos, gracias.'
    f'</div>',
    unsafe_allow_html=True,
)

# ── Equipo femenino ────────────────────────────────────────────────────────────
st.markdown(
    f'<div style="background:#FFF8E1;border-left:3px solid #E8A020;border-radius:4px;'
    f'padding:12px 16px;font-size:0.84rem;color:{TEXT};margin-bottom:16px;">'
    f'<strong>Equipo femenino:</strong> pese a los esfuerzos realizados, no ha sido posible '
    f'conseguir los datos necesarios para incluir al equipo femenino en este dashboard. '
    f'Sentimos no poder reflejar su historia y contribución al club aquí. '
    f'</div>',
    unsafe_allow_html=True,
)

# ── Coordinador principal ──────────────────────────────────────────────────────
st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
st.markdown(
    f'<div class="card" style="border-left:4px solid {RED_DARK};text-align:center;padding:32px 24px;">'
    f'  <div style="font-size:0.62rem;letter-spacing:0.22em;color:{GRAY};text-transform:uppercase;'
    f'font-weight:700;margin-bottom:10px;">Coordinador · Fuente principal de datos</div>'
    f'  <div style="font-size:1.7rem;font-weight:900;color:{RED_DARK};letter-spacing:0.04em;">'
    f'José Arregui</div>'
    f'</div>',
    unsafe_allow_html=True,
)


# ── Resto de colaboradores ─────────────────────────────────────────────────────
colaboradores = [
    "Alfredo Martínez",
    "Juanjo Baztán",
    "Miguel Ángel Flamarique",
    "Carlos Sánchez",
    "Satur Esain",
    "Alfredo Martínez",
    "Juan Antonio Bariain",
    "Sergio Valencia",
    "Enekoiz Markina",
    "Íñigo Arregui",
    "Jonás Irisarri",
    "Pili Úriz",
    "Jose Vicente Arregui",
    "Rubén Sanz",
    "Sergio Irisarri",
    "Santi Arrastia",
    "Aitor Inchusta",
    "Víctor Sanz",
    "Jaime Sanz",
    "Iñaki Flamarique",
    "Marcos de la Rosa",
    "Pablo Gil",
    "Iván Sánchez",
    "Oscar Ezcurra",
    "David de la Rosa",
    "Diego Gil",
    "Álvaro Inchusta",
    "Javier Ríos",
    "Abel Arregui",
]

st.markdown('<div style="height:20px"></div>', unsafe_allow_html=True)
st.markdown(
    f'<span class="section-label">Colaboradores</span>',
    unsafe_allow_html=True,
)

# Render a CSS grid of name pills
pills_html = '<div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:4px;">'
for name in colaboradores:
    pills_html += (
        f'<div style="background:{WHITE};border:1px solid {GRID};border-left:3px solid {RED};'
        f'border-radius:6px;padding:10px 16px;font-size:0.85rem;font-weight:600;'
        f'color:{TEXT};white-space:nowrap;">{name}</div>'
    )
pills_html += '</div>'

st.markdown(f'<div class="card">{pills_html}</div>', unsafe_allow_html=True)

footer()
