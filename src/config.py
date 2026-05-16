# src/config.py
import json
import os
import sys

# ==============================================================================
# CONFIGURACIÓN GENERAL Y DIMENSIONES
# ==============================================================================
ANCHO, ALTO = 1200, 800
FPS = 60

# ==============================================================================
# PALETA DE COLORES PREMIUM (MINIMALISTA OSCURO)
# ==============================================================================
COLOR_BG = (30, 30, 30)
COLOR_PANEL = (38, 38, 38)
COLOR_TEXTO_MAIN = (240, 240, 242)
COLOR_TEXTO_MUTED = (110, 110, 115)
COLOR_LINEA = (48, 48, 50)

# Estados de las celdas de juego y alertas
COLOR_BORDE_CELL = (65, 65, 68)
COLOR_VERDE = (46, 117, 89)
COLOR_AMARILLO = (181, 147, 54)
COLOR_GRIS = (55, 55, 58)
COLOR_ROJO = (180, 60, 60)

# ==============================================================================
# ADMINISTRADOR DE RUTAS PARA CARPETA DE APOYO EXTERNA
# ==============================================================================
def obtener_ruta_recurso(ruta_relativa):
    """
    Calcula la ruta absoluta de los recursos apuntando físicamente
    a la carpeta externa que acompaña al ejecutable compilado (.exe).
    """
    if getattr(sys, 'frozen', False):
        # Si el juego se está ejecutando desde el archivo .exe compilado en dist/
        base_path = os.path.dirname(sys.executable)
    else:
        # Si estás ejecutando el código fuente normal en desarrollo con Python
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
    return os.path.join(base_path, ruta_relativa)

# ==============================================================================
# SISTEMA DE PERSISTENCIA (GUARDADO EN CARPETA DE APOYO)
# ==============================================================================
def guardar_progreso(puntos, niveles, racha, escudos, filtros):
    """Guarda los puntos, multiplicadores e inventario dentro de recursos/progreso.json."""
    data = {
        "puntos": puntos, 
        "niveles_desbloqueados": niveles, 
        "racha": racha, 
        "escudos": escudos, 
        "filtros": filtros
    }
    # Enrutamos el archivo directamente dentro de la carpeta de apoyo externa
    ruta_progreso = obtener_ruta_recurso(os.path.join("recursos", "progreso.json"))
    try:
        with open(ruta_progreso, "w", encoding="utf-8") as f: 
            json.dump(data, f)
    except Exception as e: 
        print("Error al guardar progreso en la carpeta de apoyo:", e)

def cargar_progreso():
    """Carga los datos guardados del jugador desde la carpeta de apoyo."""
    ruta_progreso = obtener_ruta_recurso(os.path.join("recursos", "progreso.json"))
    try:
        with open(ruta_progreso, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data["puntos"], data["niveles_desbloqueados"], data["racha"], data.get("escudos", 0), data.get("filtros", 0)
    except FileNotFoundError:
        # Valores iniciales por defecto si es la primera vez que se abre el juego
        return 100, [1], 1, 0, 0