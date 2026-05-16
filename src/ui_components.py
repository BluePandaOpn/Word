# src/ui_components.py
import pygame
import random
from src.config import COLOR_TEXTO_MAIN, COLOR_TEXTO_MUTED, COLOR_BORDE_CELL, COLOR_VERDE, COLOR_AMARILLO, COLOR_GRIS

class Boton:
    def __init__(self, x, y, ancho, alto, texto, activo=True):
        self.rect = pygame.Rect(x, y, ancho, alto)
        self.texto = texto
        self.color_borde = (80, 80, 83)
        self.hover = False
        self.activo = activo

    def actualizar(self, pos_mouse):
        self.hover = self.rect.collidepoint(pos_mouse) if self.activo else False

    def dibujar(self, superficie, fuente):
        if not self.activo:
            pygame.draw.rect(superficie, (45, 45, 48), self.rect, width=1, border_radius=18)
            sup_txt = fuente.render(self.texto, True, (70, 70, 73))
        else:
            color = COLOR_TEXTO_MAIN if self.hover else self.color_borde
            pygame.draw.rect(superficie, color, self.rect, width=1, border_radius=18)
            sup_txt = fuente.render(self.texto, True, COLOR_TEXTO_MAIN if self.hover else COLOR_TEXTO_MUTED)
        
        rect_txt = sup_txt.get_rect(center=self.rect.center)
        superficie.blit(sup_txt, rect_txt)


class TecladoVirtual:
    def __init__(self, centro_x, y_inicio):
        # Distribución QWERTY refinada. Usamos solo la Ñ como su propia tecla independiente.
        self.filas_letras = [
            ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
            ["A", "S", "D", "F", "G", "H", "J", "K", "L", "\u00d1"], # Modificado a solo "Ñ"
            ["Z", "X", "C", "V", "B", "N", "M"]
        ]
        self.estado_letras = {}
        self.reiniciar_estados()
        self.tecla_w, self.tecla_h = 38, 46
        self.margen = 8
        self.teclas_rects = {}
        
        py = y_inicio
        for idx_fila, fila in enumerate(self.filas_letras):
            ancho_fila = len(fila) * self.tecla_w + (len(fila) - 1) * self.margen
            px = centro_x - (ancho_fila // 2)
            for letra in fila:
                self.teclas_rects[letra] = (pygame.Rect(px, py, self.tecla_w, self.tecla_h), idx_fila)
                px += self.tecla_w + self.margen
            py += self.tecla_h + self.margen

    def reiniciar_estados(self):
        # Añadida explícitamente la Ñ al abecedario de control interno para evitar KeyErrors
        for l in "QWERTYUIOPASDFGHJKL\u00d1ZXCVBNM": 
            self.estado_letras[l] = None

    def actualizar_letra(self, letra, nuevo_estado):
        letra = letra.upper()
        if letra not in self.estado_letras: return
        estado_actual = self.estado_letras[letra]
        if estado_actual == COLOR_VERDE: return
        if estado_actual == COLOR_AMARILLO and nuevo_estado != COLOR_VERDE: return
        self.estado_letras[letra] = nuevo_estado

    def aplicar_filtro_gris(self, palabra_secreta):
        incorrectas = [l for l in "QWERTYUIOPASDFGHJKL\u00d1ZXCVBNM" if l not in palabra_secreta]
        if len(incorrectas) >= 3:
            for l in random.sample(incorrectas, 3): 
                self.estado_letras[l] = COLOR_GRIS

    def dibujar(self, superficie, fuente):
        for letra, (rect, _) in self.teclas_rects.items():
            color_fondo = self.estado_letras[letra]
            if color_fondo:
                pygame.draw.rect(superficie, color_fondo, rect, border_radius=6)
                color_texto = COLOR_TEXTO_MAIN
            else:
                pygame.draw.rect(superficie, COLOR_BORDE_CELL, rect, width=1, border_radius=6)
                color_texto = COLOR_TEXTO_MUTED
            
            sup_l = fuente.render(letra, True, color_texto)
            superficie.blit(sup_l, sup_l.get_rect(center=rect.center))