import os
import subprocess
import streamlit as st

# --- TRUCO DE DESPLIEGUE: Forzar la instalación de los componentes de Playwright en el servidor ---
if not os.path.exists(os.path.expanduser("~/.cache/ms-playwright")):
    with st.spinner("Configurando componentes analíticos en el servidor... (Esto solo tarda un momento)"):
        try:
            subprocess.run(["playwright", "install", "chromium"], check=True)
        except Exception as e:
            st.error(f"Error instalando componentes de fondo: {e}")
# --------------------------------------------------------------------------------------------------

import sqlite3
import json
from datetime import datetime

# Configuración de apariencia estética de la Web App
st.set_page_config(page_title="SAAS Resultados ID", page_icon="🎯", layout="centered")

# Encabezados de marca corporativa
st.title("🎯 Algoritmo de Discrepancias Contextuales")
st.caption(f"SAAS RESULTADOS ID — Sistema Operativo para Flashscore | Jornada: {datetime.now().strftime('%d/%m/%Y')}")
st.write("Introduce el nombre de un equipo o partido para obtener exclusivamente sus señales de ejecución.")

# Buscador reactivo
query = st.text_input("🔍 Buscar partido de la jornada (Ej: Vllaznia, Elbasani o Real Madrid):", "").lower().strip()

if query:
    # Conexión rápida al backend SQLite local
    conn = sqlite3.connect('futbol_triggers.db')
    cursor = conn.cursor()
    
    # Búsqueda mediante comodines de SQL para mitigar errores de tipeo del usuario
    cursor.execute('''
        SELECT partido_display, gatillos FROM predicciones_jornada 
        WHERE partido_search LIKE ? AND fecha = ?
    ''', (f'%{query}%', datetime.now().strftime("%Y-%m-%d")))
    
    resultado = cursor.fetchone()
    conn.close()
    
    if resultado:
        partido_nombre, gatillos_json = resultado
        gatillos = json.loads(gatillos_json)
        
        st.write("")
        st.subheader(f"🏟️ Análisis Operativo: {partido_nombre}")
        st.markdown("---")
        
        # Despliegue selectivo de gatillos activos
        for g in gatillos:
            if "mensaje" in g:
                st.info(f"💡 {g['mensaje']}")
            else:
                with st.expander(f"📈 Mercado: {g['mercado']}", expanded=True):
                    st.markdown(f"⚡ **Acción recomendada:** `{g['accion']}`")
                    st.markdown(f"📋 **Sustento Analítico:** *{g['sustento']}*")
    else:
        st.error("No se encontraron registros indexados para este partido en la jornada de hoy. Asegúrate de ejecutar el scraper primero.")