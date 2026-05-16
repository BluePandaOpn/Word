# src/gameplay.py
import pygame
from src.config import COLOR_BG, COLOR_TEXTO_MAIN, COLOR_BORDE_CELL, COLOR_VERDE, COLOR_AMARILLO, COLOR_GRIS

class Casilla:
    def __init__(self, x, y, tamano):
        self.rect = pygame.Rect(x, y, tamano, tamano)
        self.letra = ""
        self.color_fondo = COLOR_BG
        self.revelada = False

    def dibujar(self, superficie, fuente):
        if self.revelada:
            pygame.draw.rect(superficie, self.color_fondo, self.rect, border_radius=4)
        else:
            color_borde = COLOR_TEXTO_MAIN if self.letra else COLOR_BORDE_CELL
            pygame.draw.rect(superficie, color_borde, self.rect, width=1, border_radius=4)
        if self.letra:
            sup_letra = fuente.render(self.letra, True, COLOR_TEXTO_MAIN)
            superficie.blit(sup_letra, sup_letra.get_rect(center=self.rect.center))

class Tablero:
    def __init__(self, centro_x, centro_y, max_filas=6):
        self.filas = max_filas
        self.columnas = 5
        self.intentos = []
        self.intento_actual = ""
        tamano, margen = 58, 12
        x_inicio = centro_x - ((5 * tamano + 4 * margen) // 2)
        y_inicio = centro_y - ((self.filas * tamano + (self.filas - 1) * margen) // 2)

        self.grid = [[Casilla(x_inicio + c*(tamano+margen), y_inicio + f*(tamano+margen), tamano) 
                      for c in range(5)] for f in range(self.filas)]

    def añadir_letra(self, letra):
        if len(self.intento_actual) < 5 and len(self.intentos) < self.filas:
            self.intento_actual += letra.upper()
            self.grid[len(self.intentos)][len(self.intento_actual)-1].letra = self.intento_actual[-1]

    def borrar_letra(self):
        if len(self.intento_actual) > 0:
            self.grid[len(self.intentos)][len(self.intento_actual)-1].letra = ""
            self.intento_actual = self.intento_actual[:-1]

    def procesar_intento(self, palabra_secreta, teclado):
        if len(self.intento_actual) != 5: return "INCOMPLETA", 0
        f = len(self.intentos)
        bono = 0
        for c in range(5):
            letra = self.intento_actual[c]
            if letra == palabra_secreta[c]: col = COLOR_VERDE; bono += 1
            elif letra in palabra_secreta: col = COLOR_AMARILLO; bono += 1
            else: col = COLOR_GRIS
            self.grid[f][c].color_fondo = col
            self.grid[f][c].revelada = True
            teclado.actualizar_letra(letra, col)
        self.intentos.append(self.intento_actual)
        res = self.intento_actual
        self.intento_actual = ""
        return res, bono

    def dibujar(self, superficie, fuente):
        for fila in self.grid:
            for casilla in fila: casilla.dibujar(superficie, fuente)