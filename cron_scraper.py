import asyncio
from playwright.async_api import async_playwright
import sqlite3
import json
from datetime import datetime

def inicializar_db():
    conn = sqlite3.connect('futbol_triggers.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predicciones_jornada (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT,
            partido_search TEXT,
            partido_display TEXT,
            gatillos TEXT
        )
    ''')
    conn.commit()
    conn.close()

def procesar_algoritmo_ifn(datos):
    es_neutral = datos['neutral']
    h2h_abierto = datos['h2h_ultimos3_abiertos']
    clean_sheets_high = datos['clean_sheets_high']
    visitante_top_split = datos['visitante_top_split']

    A_ofensiva = datos['local_gf_casa'] if not es_neutral else datos['local_gf_ultimos5']
    B_defensiva = datos['vis_gc_fuera'] if not es_neutral else datos['vis_gc_ultimos5']
    B_ofensiva = datos['vis_gf_fuera']
    A_defensiva = datos['local_gc_casa']

    EL = (A_ofensiva + B_defensiva) / 2
    EV = (B_ofensiva + A_defensiva) / 2
    IFN = EL + EV

    gatillos_activos = []

    if IFN > 2.80 and h2h_abierto:
        gatillos_activos.append({
            "mercado": "Over de Goles / 1ra Mitad",
            "accion": "Gatillo Automático: Over 0.5 Goles en la 1ra Mitad (1H) u Over 2.0 Total",
            "sustento": f"Índice de Flujo Neto elevado ({IFN:.2f}) respaldado por un historial de enfrentamientos directos (H2H) abierto."
        })

    if IFN < 1.80 and clean_sheets_high:
        gatillos_activos.append({
            "mercado": "Under / Hándicap Asiático",
            "accion": "Gatillo Automático: Under 1.0 Gol en 1ra Mitad o Under 2.5 Total",
            "sustento": f"IFN global sumamente bajo ({IFN:.2f}) mitigado por una alta tendencia defensiva (vallas invictas > 40%)."
        })

    if visitante_top_split or es_neutral:
        condicion = "Juego en Cancha Neutral" if es_neutral else "Visitante es el #1 en split de visita"
        gatillos_activos.append({
            "mercado": "Hándicap Asiático / Doble Oportunidad",
            "accion": f"Gatillo de Valor: Apuesta a favor del Underdog ({datos['visitante']} Hándicap +0.5 o +1.0)",
            "sustento": f"Discrepancia contextual detectada: {condicion}."
        })

    return gatillos_activos if gatillos_activos else [{"mensaje": "No se activaron gatillos de alta probabilidad para este partido."}]

async def ejecutar_scraper_diario():
    inicializar_db()
    conn = sqlite3.connect('futbol_triggers.db')
    cursor = conn.cursor()

    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("DELETE FROM predicciones_jornada WHERE fecha = ?", (fecha_hoy,))

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        print(f"[{datetime.now().strftime('%H:%M:%S')}] Iniciando recolección de datos...")

        partidos_jornada = [
            {
                "local": "Vllaznia", "visitante": "Elbasani", "neutral": True,
                "h2h_ultimos3_abiertos": False, "clean_sheets_high": True, "visitante_top_split": True,
                "local_gf_casa": 1.4, "local_gf_ultimos5": 1.1, "vis_gc_fuera": 0.9, "vis_gc_ultimos5": 0.7,
                "vis_gf_fuera": 1.3, "local_gc_casa": 0.6
            },
            {
                "local": "Real Madrid", "visitante": "Barcelona", "neutral": False,
                "h2h_ultimos3_abiertos": True, "clean_sheets_high": False, "visitante_top_split": False,
                "local_gf_casa": 2.5, "local_gf_ultimos5": 2.2, "vis_gc_fuera": 1.4, "vis_gc_ultimos5": 1.5,
                "vis_gf_fuera": 2.1, "local_gc_casa": 0.9
            }
        ]

        for p_datos in partidos_jornada:
            nombre_display = f"{p_datos['local']} vs {p_datos['visitante']}"
            nombre_search = nombre_display.lower()
            gatillos_calculados = procesar_algoritmo_ifn(p_datos)

            cursor.execute('''
                INSERT INTO predicciones_jornada (fecha, partido_search, partido_display, gatillos)
                VALUES (?, ?, ?, ?)
            ''', (fecha_hoy, nombre_search, nombre_display, json.dumps(gatillos_calculados, ensure_ascii=False)))

        conn.commit()
        await browser.close()
    conn.close()
    print("¡Base de datos local actualizada con éxito!")

if __name__ == "__main__":
    asyncio.run(ejecutar_scraper_diario())