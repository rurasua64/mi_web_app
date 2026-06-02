import streamlit as st
import sqlite3
import json
from datetime import datetime

st.set_page_config(page_title="SAAS Resultados ID", page_icon="🎯", layout="centered")
st.title("🎯 Algoritmo de Discrepancias Contextuales")
st.caption(f"Sistema Operativo de Predicciones | Jornada: {datetime.now().strftime('%d/%m/%Y')}")
st.write("Escribe el nombre de un equipo para obtener sus señales operativas.")

query = st.text_input("🔍 Buscar partido (Ej: Vllaznia o Real Madrid):", "").lower().strip()

if query:
    conn = sqlite3.connect('futbol_triggers.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT partido_display, gatillos FROM predicciones_jornada 
        WHERE partido_search LIKE ? AND fecha = ?
    ''', (f'%{query}%', datetime.now().strftime("%Y-%m-%d")))

    resultado = cursor.fetchone()
    conn.close()

    if resultado:
        partido_nombre, gatillos_json = resultado
        gatillos = json.loads(gatillos_json)
        st.subheader(f"🏟️ Análisis: {partido_nombre}")
        st.markdown("---")

        for g in gatillos:
            if "mensaje" in g:
                st.info(f"💡 {g['mensaje']}")
            else:
                with st.expander(f"📈 Mercado: {g['mercado']}", expanded=True):
                    st.markdown(f"⚡ **Acción recomendada:** `{g['accion']}`")
                    st.markdown(f"📋 **Sustento Analítico:** *{g['sustento']}*")
    else:
        st.error("No se encontraron registros indexados para hoy.")