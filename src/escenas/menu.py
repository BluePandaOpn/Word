# src/escenas/menu.py
import pygame
import sys
from src.config import ANCHO, COLOR_BG, COLOR_LINEA, COLOR_TEXTO_MAIN, COLOR_TEXTO_MUTED
from src.ui_components import Boton

class EscenaMenu:
    def __init__(self, motor):
        self.motor = motor
        self.btn_jugar = Boton(ANCHO//2 - 100, 340, 200, 45, "EMPEZAR PARTIDA")
        self.btn_modo = Boton(ANCHO//2 - 100, 405, 200, 40, "MODO: ESTÁNDAR")
        self.btn_tienda = Boton(ANCHO//2 - 100, 465, 200, 45, "TIENDA Y NIVELES")

    def actualizar(self):
        pos_mouse = pygame.mouse.get_pos()
        self.btn_jugar.actualizar(pos_mouse)
        self.btn_modo.actualizar(pos_mouse)
        self.btn_tienda.actualizar(pos_mouse)

        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Alternar entre Modo Estándar y Modo Blitz
                if self.btn_modo.rect.collidepoint(pos_mouse):
                    self.motor.modo_blitz = not self.motor.modo_blitz
                    self.btn_modo.texto = "MODO: BLITZ ⏱️" if self.motor.modo_blitz else "MODO: ESTÁNDAR"
                
                # Iniciar partida cargando la música correspondiente
                if self.btn_jugar.rect.collidepoint(pos_mouse):
                    self.motor.escena_juego.preparar_partida()
                    self.motor.cambiar_estado("JUEGO")
                
                # Ir a la Tienda
                if self.btn_tienda.rect.collidepoint(pos_mouse):
                    self.motor.cambiar_estado("NIVELES")

    def dibujar(self):
        self.motor.ventana.fill(COLOR_BG)
        
        # Título principal del juego
        sup_t = self.motor.fuentes["titulo"].render("W O R D", True, COLOR_TEXTO_MAIN)
        self.motor.ventana.blit(sup_t, sup_t.get_rect(center=(ANCHO//2, 200)))
        pygame.draw.line(self.motor.ventana, COLOR_LINEA, (ANCHO//2 - 80, 245), (ANCHO//2 + 80, 245), 1)
        
        # Dibujar botones interactivos
        self.btn_jugar.dibujar(self.motor.ventana, self.motor.fuentes["btn"])
        self.btn_modo.dibujar(self.motor.ventana, self.motor.fuentes["btn"])
        self.btn_tienda.dibujar(self.motor.ventana, self.motor.fuentes["btn"])
        
        # Panel inferior con estadísticas resumidas del progreso global
        txt_inf = f"PUNTOS: {self.motor.puntos}  |  COMBO: x{self.motor.racha}  |  ESCUDOS: {self.motor.num_escudos}  |  FILTROS: {self.motor.num_filtros}"
        sup_pts = self.motor.fuentes["sub"].render(txt_inf, True, COLOR_TEXTO_MUTED)
        self.motor.ventana.blit(sup_pts, sup_pts.get_rect(center=(ANCHO//2, 560)))