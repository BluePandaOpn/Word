# src/escenas/tienda.py
import pygame
import sys
from src.config import ANCHO, COLOR_BG, COLOR_PANEL, COLOR_TEXTO_MAIN, COLOR_TEXTO_MUTED, COLOR_VERDE, COLOR_GRIS, COLOR_AMARILLO, COLOR_LINEA
from src.ui_components import Boton
from src.config import guardar_progreso

class EscenaTienda:
    def __init__(self, motor):
        self.motor = motor
        self.btn_volver = Boton(50, 45, 140, 34, "← MENÚ")
        self.btn_buy_escudo = Boton(ANCHO//2 - 240, 640, 220, 40, "COMPRAR ESCUDO (150)")
        self.btn_buy_filtro = Boton(ANCHO//2 + 20, 640, 220, 40, "COMPRAR FILTRO (100)")

    def actualizar(self):
        pos_mouse = pygame.mouse.get_pos()
        self.btn_volver.actualizar(pos_mouse)
        self.btn_buy_escudo.actualizar(pos_mouse)
        self.btn_buy_filtro.actualizar(pos_mouse)

        # Matriz dinámica de rectángulos para detectar interacciones en la lista de niveles
        botones_niveles = []
        inicio_x, inicio_y = (ANCHO - (4 * 220 + 3 * 30)) // 2, 150
        for idx, lvl in enumerate(self.motor.lista_niveles):
            bx = inicio_x + (idx % 4) * (220 + 30)
            by = inicio_y + (idx // 4) * (75 + 15)
            botones_niveles.append((pygame.Rect(bx, by, 220, 75), lvl))

        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Volver al menú (mantiene sonando la pista menu.mp3 sin reiniciar)
                if self.btn_volver.rect.collidepoint(pos_mouse): 
                    self.motor.cambiar_estado("MENU")
                
                # Comprar un Escudo adicional si el saldo lo permite
                if self.btn_buy_escudo.rect.collidepoint(pos_mouse) and self.motor.puntos >= 150:
                    self.motor.puntos -= 150
                    self.motor.num_escudos += 1
                    self.salvar()
                    
                # Comprar un Filtre Gris de descarte si el saldo lo permite
                if self.btn_buy_filtro.rect.collidepoint(pos_mouse) and self.motor.puntos >= 100:
                    self.motor.puntos -= 100
                    self.motor.num_filtros += 1
                    self.salvar()

                # Lógica de clicks sobre las tarjetas de nivel
                for rect, lvl in botones_niveles:
                    if rect.collidepoint(pos_mouse):
                        num = lvl["numero"]
                        # Si ya está comprado, seleccionarlo e iniciar Gameplay con juego.mp3
                        if num in self.motor.niveles_desbloqueados:
                            self.motor.nivel_actual_idx = num - 1
                            self.motor.escena_juego.preparar_partida()
                            self.motor.cambiar_estado("JUEGO")
                        # Si está bloqueado pero hay suficientes puntos, adquirirlo
                        elif self.motor.puntos >= lvl["precio"]:
                            self.motor.puntos -= lvl["precio"]
                            self.motor.niveles_desbloqueados.append(num)
                            self.salvar()

    def salvar(self):
        """Sincroniza el estado actual de las variables económicas en el progreso.json."""
        guardar_progreso(
            self.motor.puntos, 
            self.motor.niveles_desbloqueados, 
            self.motor.racha, 
            self.motor.num_escudos, 
            self.motor.num_filtros
        )

    def dibujar(self):
        self.motor.ventana.fill(COLOR_BG)
        self.btn_volver.dibujar(self.motor.ventana, self.motor.fuentes["btn"])
        
        # Encabezado principal de la tienda
        sup_t = self.motor.fuentes["titulo"].render("TIENDA GLOBAL", True, COLOR_TEXTO_MAIN)
        self.motor.ventana.blit(sup_t, sup_t.get_rect(center=(ANCHO//2, 65)))
        self.motor.ventana.blit(self.motor.fuentes["sub"].render(f"PUNTOS: {self.motor.puntos}", True, COLOR_TEXTO_MAIN), (ANCHO - 180, 52))

        # Dibujar rejilla contenedora de niveles en pantalla (4 columnas por fila)
        inicio_x, inicio_y = (ANCHO - (4 * 220 + 3 * 30)) // 2, 150
        for idx, lvl in enumerate(self.motor.lista_niveles):
            rect = pygame.Rect(inicio_x + (idx % 4) * (220 + 30), inicio_y + (idx // 4) * (75 + 15), 220, 75)
            es_desbloqueado = lvl["numero"] in self.motor.niveles_desbloqueados
            es_activo = (lvl["numero"] - 1) == self.motor.nivel_actual_idx and es_desbloqueado
            
            color_borde = COLOR_VERDE if es_activo else (COLOR_TEXTO_MAIN if es_desbloqueado else COLOR_GRIS)
            pygame.draw.rect(self.motor.ventana, COLOR_PANEL, rect, border_radius=10)
            pygame.draw.rect(self.motor.ventana, color_borde, rect, width=1, border_radius=10)
            
            txt_nom = self.motor.fuentes["btn"].render(lvl["nombre"].upper(), True, COLOR_TEXTO_MAIN if es_desbloqueado else COLOR_TEXTO_MUTED)
            self.motor.ventana.blit(txt_nom, (rect.x + 15, rect.y + 14))
            
            inf_str = "ACTIVO" if es_activo else ("DISPONIBLE" if es_desbloqueado else f"COMPRAR: {lvl['precio']} PTS")
            col_inf = COLOR_VERDE if es_activo else (COLOR_TEXTO_MUTED if es_desbloqueado else COLOR_AMARILLO)
            self.motor.ventana.blit(self.motor.fuentes["sub"].render(inf_str, True, col_inf), (rect.x + 15, rect.y + 40))

        # Línea divisoria y sección inferior de powerups / herramientas modificadoras
        pygame.draw.line(self.motor.ventana, COLOR_LINEA, (150, 560), (1050, 560), 1)
        sup_lbl = self.motor.fuentes["grid"].render("MODIFICADORES / HERRAMIENTAS", True, COLOR_TEXTO_MAIN)
        self.motor.ventana.blit(sup_lbl, sup_lbl.get_rect(center=(ANCHO//2, 595)))
        
        # Renderizar botones de compra e indicadores de cantidad en el inventario
        self.btn_buy_escudo.dibujar(self.motor.ventana, self.motor.fuentes["btn"])
        self.btn_buy_filtro.dibujar(self.motor.ventana, self.motor.fuentes["btn"])
        self.motor.ventana.blit(self.motor.fuentes["sub"].render(f"En Inventario: {self.motor.num_escudos}", True, COLOR_TEXTO_MUTED), (ANCHO//2 - 240, 690))
        self.motor.ventana.blit(self.motor.fuentes["sub"].render(f"En Inventario: {self.motor.num_filtros}", True, COLOR_TEXTO_MUTED), (ANCHO//2 + 20, 690))