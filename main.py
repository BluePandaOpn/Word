# main.py
import os
import sys

# Asegurar rutas correctas
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.core import MotorJuego

if __name__ == "__main__":
    juego = MotorJuego()
    juego.ejecutar()