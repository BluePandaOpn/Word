# src/escenas/carga.py
import pygame
import sys
import os
from src.config import ANCHO, ALTO, COLOR_BG, COLOR_TEXTO_MUTED, obtener_ruta_recurso

class EscenaCarga:
    def __init__(self, motor):
        self.motor = motor
        self.tiempo_pantalla = 3.0  # Duración exacta de la pantalla de carga en segundos
        self.cronometro = 0.0
        
        # 📌 RUTA COMPATIBLE TANTO EN DESARROLLO COMO EN EL .EXE COMPILADO
        ruta_logo = obtener_ruta_recurso(os.path.join("src", "audio", "logos.png"))
        
        try:
            if os.path.exists(ruta_logo):
                # Cargar el logotipo con soporte de canal alfa (transparencias)
                self.logo_img = pygame.image.load(ruta_logo).convert_alpha()
                # Escalar el logotipo a un tamaño estándar minimalista y elegante (200x200)
                self.logo_img = pygame.transform.scale(self.logo_img, (670, 170))
                self.rect_logo = self.logo_img.get_rect(center=(ANCHO // 2, ALTO // 2 - 20))
            else:
                print(f"Advertencia: No se encontró el archivo de imagen en {ruta_logo}")
                self.logo_img = None
        except Exception as e:
            print(f"Error crítico al cargar el logotipo .png: {e}")
            self.logo_img = None

    def actualizar(self, dt):
        """Suma el delta-time real por fotograma para realizar una transición exacta."""
        self.cronometro += dt
        
        # Mantener la captura de eventos activa para permitir cerrar la ventana durante la carga
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # Al cumplirse los 3 segundos, disparamos el cambio de estado con música al menú principal
        if self.cronometro >= self.tiempo_pantalla:
            self.motor.cambiar_estado("MENU")

    def dibujar(self):
        """Renderiza los componentes en la ventana."""
        # Fondo oscuro desaturado (30, 30, 30)
        self.motor.ventana.fill(COLOR_BG)
        
        if self.logo_img:
            # Dibujar tu logotipo centrado en pantalla
            self.motor.ventana.blit(self.logo_img, self.rect_logo)
        else:
            # Texto de respaldo premium en caso de que falte el recurso visual
            sup_c = self.motor.fuentes["titulo"].render("L O A D I N G", True, COLOR_TEXTO_MUTED)
            self.motor.ventana.blit(sup_c, sup_c.get_rect(center=(ANCHO // 2, ALTO // 2)))
            
        # Mensaje flotante inferior de inicialización
        sup_cargando = self.motor.fuentes["sub"].render("INICIALIZANDO MOTOR...", True, COLOR_TEXTO_MUTED)
        self.motor.ventana.blit(sup_cargando, sup_cargando.get_rect(center=(ANCHO // 2, ALTO // 2 + 140)))