import pandas as pd
from pathlib import Path
import streamlit as st

DATA_DIR = Path(__file__).parent.parent / "data"

_JUGADOR_COLS = [
    "orden", "temporada", "id_temp", "id_jugador", "num_camiseta",
    "nombre", "apellido1", "apellido2", "nombre_completo",
    "goles_liga", "goles_copa", "total_goles",
    "amarillas", "rojas", "total_tarjetas", "comentario",
]

_TEMPORADA_COLS = [
    "temporada", "id_general", "id_lagun", "torneo", "participa",
    "posicion_liga", "campeon_liga", "posicion_copa", "campeon_copa",
    "pos_supercopa", "pos_deport",
]


@st.cache_data
def load_data():
    excel_files = list(DATA_DIR.glob("*.xlsx")) + list(DATA_DIR.glob("*.xls"))
    if not excel_files:
        return None, None

    try:
        df_j = pd.read_excel(excel_files[0], sheet_name=0)
        df_t = pd.read_excel(excel_files[0], sheet_name=1)

        df_j.columns = _JUGADOR_COLS
        df_t.columns = _TEMPORADA_COLS

        for col in ["total_goles", "goles_liga", "goles_copa", "amarillas", "rojas", "total_tarjetas"]:
            df_j[col] = pd.to_numeric(df_j[col], errors="coerce")

        for col in ["posicion_liga", "posicion_copa", "pos_supercopa", "pos_deport"]:
            df_t[col] = pd.to_numeric(df_t[col], errors="coerce")

        df_t["campeon_liga"] = df_t["campeon_liga"].astype(str).str.strip().str.upper()
        df_t["campeon_copa"] = df_t["campeon_copa"].astype(str).str.strip().str.upper()

        return df_j, df_t
    except Exception as e:
        st.error(f"Error leyendo el Excel: {e}")
        return None, None
