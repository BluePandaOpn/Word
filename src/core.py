# src/core.py
import pygame
import sys
import json
import os
from src.config import ANCHO, ALTO, FPS, cargar_progreso, obtener_ruta_recurso
from src.escenas.carga import EscenaCarga
from src.escenas.menu import EscenaMenu
from src.escenas.tienda import EscenaTienda
from src.escenas.juego_blitz import EscenaJuego

class MotorJuego:
    def __init__(self) -> None:
        pygame.init()
        # Inicializar el mezclador de audio con parámetros estándar de alta calidad
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        
        self.ventana = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Word - Architecture Master")
        self.reloj = pygame.time.Clock()

        # Fuentes tipográficas compartidas por todo el software
        self.fuentes = {
            "titulo": pygame.font.SysFont("Segoe UI", 42, bold=True),
            "sub": pygame.font.SysFont("Segoe UI", 16),
            "grid": pygame.font.SysFont("Segoe UI", 24, bold=True),
            "key": pygame.font.SysFont("Segoe UI", 16, bold=True),
            "btn": pygame.font.SysFont("Segoe UI", 14, bold=True)
        }

        # Cargar vocabulario JSON externo
        try:
            with open("vocabulario.json", "r", encoding="utf-8") as f:
                self.lista_niveles = json.load(f)["niveles"]
        except Exception as e:
            print("Error fatal cargando vocabulario.json:", e)
            pygame.quit()
            sys.exit()

        # Estado Económico y Progreso Global Compartido
        self.puntos, self.niveles_desbloqueados, self.racha, self.num_escudos, self.num_filtros = cargar_progreso()
        self.nivel_actual_idx = 0
        self.modo_blitz = False

        # 🔊 RESERVA Y CONFIGURACIÓN DE CANALES DE AUDIO INDEPENDIENTES
        # Canal 0 = Música de Menú / Canal 1 = Música de Juego (Superpuesta)
        self.canal_menu = pygame.mixer.Channel(0)
        self.canal_juego = pygame.mixer.Channel(1)

        # 📌 RUTAS ABSOLUTAS INTELIGENTES COMPATIBLES CON PYINSTALLER (.EXE)
        ruta_menu_mp3 = obtener_ruta_recurso(os.path.join("src", "audio", "menu.mp3"))
        ruta_juego_mp3 = obtener_ruta_recurso(os.path.join("src", "audio", "juego.mp3"))

        try:
            self.sound_menu = pygame.mixer.Sound(ruta_menu_mp3)
            self.sound_juego = pygame.mixer.Sound(ruta_juego_mp3)
        except Exception as e:
            print(f"Advertencia: Error al cargar los archivos de audio: {e}")
            self.sound_menu = None
            self.sound_juego = None

        # Instanciar las Escenas del Paquete del Proyecto
        self.escena_carga = EscenaCarga(self)
        self.escena_menu = EscenaMenu(self)
        self.escena_tienda = EscenaTienda(self)
        self.escena_juego = EscenaJuego(self)

        # El juego inicia estrictamente en la Pantalla de Carga (en silencio absoluto)
        self.estado_actual = "CARGA"

    def cambiar_estado(self, nuevo_estado: str) -> None:
        """Administrador central de estados que controla la mezcla y superposición de audio."""
        self.estado_actual = nuevo_estado
        
        if not self.sound_menu or not self.sound_juego:
            return

        # 🎛️ CONTROL DE MEZCLA EN TIEMPO REAL (EFECTO DUCKING)
        if nuevo_estado == "MENU":
            # Si venimos de la pantalla de carga, disparamos el canal del menú en bucle infinito
            if not self.canal_menu.get_busy():
                self.canal_menu.play(self.sound_menu, loops=-1)
            
            # Si regresamos desde una partida, desvanecemos suavemente la música de juego
            if self.canal_juego.get_busy():
                self.canal_juego.fadeout(500)
            
            # Establecemos el volumen principal del menú al 40%
            self.canal_menu.set_volume(0.4)

        elif nuevo_estado == "NIVELES":
            # La tienda comparte el mismo canal y volumen del menú principal de forma fluida
            self.canal_menu.set_volume(0.4)

        elif nuevo_estado == "JUEGO":
            # MANTENEMOS la música del menú activa de fondo, pero bajamos su volumen al 12%
            self.canal_menu.set_volume(0.12)

            # Si el gameplay no ha iniciado su pista musical, la encendemos encima (Canal 1)
            if not self.canal_juego.get_busy():
                self.canal_juego.play(self.sound_juego, loops=-1)
                self.canal_juego.set_volume(0.5) # Volumen de partida al 50%

    def ejecutar(self) -> None:
        """Bucle principal del motor de juego. Distribuye actualizaciones y renders por fotograma."""
        while True:
            # Capturar el delta-time real por segundo según los FPS fijados
            dt = self.reloj.tick(FPS) / 1000.0

            # Delegación inteligente del bucle según la máquina de estados activa
            if self.estado_actual == "CARGA":
                self.escena_carga.actualizar(dt)
                self.escena_carga.dibujar()
            elif self.estado_actual == "MENU":
                self.escena_menu.actualizar()
                self.escena_menu.dibujar()
            elif self.estado_actual == "NIVELES":
                self.escena_tienda.actualizar()
                self.escena_tienda.dibujar()
            elif self.estado_actual == "JUEGO":
                self.escena_juego.actualizar(dt)
                self.escena_juego.dibujar()

            pygame.display.flip()