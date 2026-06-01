# 🎯 SAAS Resultados ID - Algoritmo de Discrepancias Contextuales

Este proyecto automatiza tu **Skill de análisis de fútbol para Flashscore**, transformando datos e inercias complejas en **Gatillos de Recomendación** directos y limpios para el usuario.

Para solucionar los problemas de lentitud en la web y evitar bloqueos de IP por parte de Flashscore, el sistema trabaja con una arquitectura de **Caché en Base de Datos Local (SQLite)** y automatización en la nube.

---

## 🛠️ Arquitectura y Componentes

1. **`cron_scraper.py` (El Motor)**: Script automatizado en segundo plano que simula la navegación en Flashscore mediante Playwright, extrae las métricas de la jornada, calcula el Índice de Flujo Neto ($IFN$) y evalúa la matriz de activación.
2. **`futbol_triggers.db` (La Memoria)**: Base de datos local SQLite compacta. Guarda las señales ya calculadas al inicio del día para que la consulta del usuario sea instantánea.
3. **`app.py` (La Interfaz)**: Web App interactiva y ligera construida con Streamlit. Cuenta con un buscador reactivo que expone **únicamente** las recomendaciones activas.
4. **GitHub Actions Workflow (`.github/workflows/scraper.yml`)**: El robot en la nube que despierta el motor todos los días a las 6:00 AM de forma gratuita.

---

## 🚀 Instalación y Uso en Local

Si deseas probar o ejecutar el entorno en tu computadora, sigue estos pasos en tu terminal:

```bash
# 1. Instalar las dependencias del proyecto
pip install -r requirements.txt

# 2. Instalar el navegador controlado para el bot
playwright install chromium

# 3. Ejecutar el scraper manualmente para generar la base de datos del día
python cron_scraper.py

# 4. Lanzar la Web App interactiva
streamlit run app.py