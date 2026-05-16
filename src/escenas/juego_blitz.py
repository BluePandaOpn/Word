# src/escenas/juego_blitz.py
import pygame
import sys
import random
from src.config import (
    ANCHO, ALTO, COLOR_BG, COLOR_LINEA, COLOR_TEXTO_MAIN, 
    COLOR_TEXTO_MUTED, COLOR_VERDE, COLOR_AMARILLO, COLOR_ROJO, 
    COLOR_PANEL, COLOR_GRIS, guardar_progreso
)
from src.ui_components import Boton, TecladoVirtual
from src.gameplay import Tablero

class EscenaJuego:
    def __init__(self, motor):
        self.motor = motor
        self.btn_volver = Boton(50, 45, 140, 34, "← MENÚ")
        self.btn_pista = Boton(130, 715, 150, 34, "PEDIR PISTA")
        self.btn_sgte = Boton(ANCHO//2 - 100, 725, 200, 36, "SIGUIENTE PALABRA")
        
        self.tablero = None
        self.teclado = TecladoVirtual(ANCHO // 2, 535)
        self.palabra_secreta = ""

    def preparar_partida(self):
        """Inicializa una nueva partida limpia cargando palabras del nivel activo."""
        lvl_data = self.motor.lista_niveles[self.motor.nivel_actual_idx]
        self.palabra_secreta = random.choice(lvl_data["palabras"])
        
        self.max_oportunidades = 6
        self.tablero = Tablero(ANCHO // 2, 325, self.max_oportunidades)
        self.teclado.reiniciar_estados()
        
        self.juego_terminado = False
        self.pistas_restantes = 2
        self.letras_pisteadas = []
        self.pista_usada = False
        self.escudo_usado = False
        self.tiempo_restante = 60.0

        # Consumo automático inteligente de la herramienta Filtro Gris
        if self.motor.num_filtros > 0:
            self.motor.num_filtros -= 1
            self.teclado.aplicar_filtro_gris(self.palabra_secreta)
            self.mensaje = "FILTRO GRIS: 3 LETRAS INCORRECTAS ELIMINADAS"
            self.color_msg = COLOR_AMARILLO
        else:
            self.mensaje = "Presiona ENTER para enviar"
            self.color_msg = COLOR_TEXTO_MUTED
        self.salvar()

    def salvar(self):
        """Guarda permanentemente los consumibles y puntos modificados en progreso.json."""
        guardar_progreso(
            self.motor.puntos, 
            self.motor.niveles_desbloqueados, 
            self.motor.racha, 
            self.motor.num_escudos, 
            self.motor.num_filtros
        )

    def actualizar(self, dt):
        """Maneja la lógica, captura el delta-time de Blitz y procesa eventos de teclado."""
        pos_mouse = pygame.mouse.get_pos()
        self.btn_volver.actualizar(pos_mouse)
        self.btn_pista.actualizar(pos_mouse)
        self.btn_sgte.actualizar(pos_mouse)

        # Restar tiempo solo en Modo Blitz dinámico
        if self.motor.modo_blitz and not self.juego_terminado:
            self.tiempo_restante -= dt
            if self.tiempo_restante <= 0:
                self.tiempo_restante = 0
                self.motor.racha = 1
                self.mensaje = f"¡TIEMPO AGOTADO! LA PALABRA ERA {self.palabra_secreta}"
                self.color_msg = COLOR_ROJO
                self.juego_terminado = True
                self.salvar()

        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Retornar al menú y conmutar a la mezcla musical del menú
                if self.btn_volver.rect.collidepoint(pos_mouse): 
                    self.motor.cambiar_estado("MENU")
                    
                if self.btn_sgte.rect.collidepoint(pos_mouse) and self.juego_terminado: 
                    self.preparar_partida()
                    
                # Pedir pista
                if self.btn_pista.rect.collidepoint(pos_mouse) and not self.juego_terminado and self.pistas_restantes > 0:
                    dispo = [i for i in range(5) if i not in self.letras_pisteadas]
                    if dispo:
                        idx = random.choice(dispo)
                        self.letras_pisteadas.append(idx)
                        self.pistas_restantes -= 1
                        self.pista_usada = True
                        self.mensaje = f"PISTA: LETRA {idx+1} ES '{self.palabra_secreta[idx]}'"
                        self.color_msg = COLOR_AMARILLO

            if event.type == pygame.KEYDOWN and not self.juego_terminado:
                if event.key == pygame.K_BACKSPACE: 
                    self.tablero.borrar_letra()
                elif event.key == pygame.K_RETURN:
                    res, letras_descubiertas = self.tablero.procesar_intento(self.palabra_secreta, self.teclado)
                    
                    if res == "INCOMPLETA":
                        self.mensaje = "LA PALABRA DEBE TENER 5 LETRAS"
                        self.color_msg = COLOR_AMARILLO
                    else:
                        # Si es modo Blitz, sumamos +2 segundos por letra acertada/movida
                        if self.motor.modo_blitz: 
                            self.tiempo_restante += (letras_descubiertas * 2)
                        
                        # Victoria
                        if res == self.palabra_secreta:
                            usados = len(self.tablero.intentos)
                            if usados <= 2 and not self.pista_usada:
                                self.motor.racha = min(4, self.motor.racha + 1)
                            
                            base = max(10, 70 - (usados * 10))
                            mult = 2 if self.motor.modo_blitz else 1
                            self.motor.puntos += (base * self.motor.racha * mult)
                            self.mensaje = f"¡GANASTE! LA PALABRA ERA {self.palabra_secreta}"
                            self.color_msg = COLOR_VERDE
                            self.juego_terminado = True
                            self.salvar()
                        
                        # Derrota (O activación reactiva del Escudo de Fallo)
                        elif len(self.tablero.intentos) >= self.max_oportunidades:
                            if self.motor.num_escudos > 0 and not self.escudo_usado:
                                self.motor.num_escudos -= 1
                                self.escudo_usado = True
                                self.max_oportunidades = 7
                                
                                # Rediseñar el tablero preservando las palabras anteriores
                                guardados = self.tablero.intentos
                                self.tablero = Tablero(ANCHO // 2, 325, self.max_oportunidades)
                                self.tablero.intentos = guardados
                                for f, pal in enumerate(self.tablero.intentos):
                                    for c in range(5):
                                        self.tablero.grid[f][c].letra = pal[c]
                                        self.tablero.grid[f][c].color_fondo = COLOR_VERDE if pal[c] == self.palabra_secreta[c] else (COLOR_AMARILLO if pal[c] in self.palabra_secreta else COLOR_GRIS)
                                        self.tablero.grid[f][c].revelada = True
                                        
                                self.mensaje = "🛡️ ¡ESCUDO ACTIVADO! INTENTO 7 OTORGADO"
                                self.color_msg = COLOR_VERDE
                                self.salvar()
                            else:
                                self.motor.racha = 1
                                self.mensaje = f"FIN DEL JUEGO. LA PALABRA ERA {self.palabra_secreta}"
                                self.color_msg = COLOR_ROJO
                                self.juego_terminado = True
                                self.salvar()
                else:
                    if event.unicode.isalpha() and len(event.unicode) == 1: 
                        self.tablero.añadir_letra(event.unicode)

        # Si usas pistas, penaliza el combo de racha devolviéndolo a x1
        if self.pista_usada and self.motor.racha > 1: 
            self.motor.racha = 1

    def dibujar_notificacion_flotante(self):
        """Genera una tarjeta flotante superior que mide el texto y se autoajusta de tamaño."""
        # Medir la longitud en píxeles del mensaje actual en tiempo real
        ancho_texto = self.motor.fuentes["grid"].size(self.mensaje)[0]
        
        # Añadir un margen (padding) simétrico a los lados
        ancho_notif = ancho_texto + 40
        alto_notif = 65
        
        x_notif = ANCHO // 2 - ancho_notif // 2
        y_notif = 130  # Altura superior despejada
        rect_notif = pygame.Rect(x_notif, y_notif, ancho_notif, alto_notif)

        # Sincronizar color del borde fino (Verde para victoria / Rojo para derrota o tiempo)
        color_borde = COLOR_VERDE if self.color_msg == COLOR_VERDE else COLOR_ROJO

        # Dibujar rectángulos flotantes estilizados
        pygame.draw.rect(self.motor.ventana, COLOR_PANEL, rect_notif, border_radius=12)
        pygame.draw.rect(self.motor.ventana, color_borde, rect_notif, width=1, border_radius=12)

        # Imprimir texto perfectamente centrado dentro de la tarjeta
        sup_txt = self.motor.fuentes["grid"].render(self.mensaje, True, COLOR_TEXTO_MAIN)
        rect_txt = sup_txt.get_rect(center=rect_notif.center)
        self.motor.ventana.blit(sup_txt, rect_txt)

    def dibujar(self):
        """Renderiza todo el entorno gráfico de la escena."""
        self.motor.ventana.fill(COLOR_BG)
        self.btn_volver.dibujar(self.motor.ventana, self.motor.fuentes["btn"])
        
        # 🎨 INTEGRACIÓN DEL LOGOTIPO MINIMALISTA EN LA CABECERA
        rect_logo_icono = pygame.Rect(ANCHO // 2 - 115, 45, 42, 42)
        pygame.draw.rect(self.motor.ventana, COLOR_VERDE, rect_logo_icono, border_radius=8)
        
        sup_letra_logo = self.motor.fuentes["grid"].render("W", True, COLOR_TEXTO_MAIN)
        rect_letra_logo = sup_letra_logo.get_rect(center=rect_logo_icono.center)
        self.motor.ventana.blit(sup_letra_logo, rect_letra_logo)

        # Título superior responsivo al Modo Blitz
        tit = self.motor.lista_niveles[self.motor.nivel_actual_idx]["nombre"].upper()
        if self.motor.modo_blitz: tit += " - MODO BLITZ ⚡"
        sup_t = self.motor.fuentes["titulo"].render(tit, True, COLOR_TEXTO_MAIN)
        rect_t = sup_t.get_rect(midleft=(ANCHO // 2 - 55, 65))
        self.motor.ventana.blit(sup_t, rect_t)
        
        pygame.draw.line(self.motor.ventana, COLOR_LINEA, (ANCHO//2 - 250, 105), (ANCHO//2 + 250, 105), 1)

        # Renderizar datos de la interfaz (HUD Lateral Flotante)
        self.motor.ventana.blit(self.motor.fuentes["grid"].render(f"SCORE: {self.motor.puntos}", True, COLOR_TEXTO_MAIN), (60, 140))
        self.motor.ventana.blit(self.motor.fuentes["sub"].render(f"COMBO: x{self.motor.racha}", True, COLOR_VERDE if self.motor.racha > 1 else COLOR_TEXTO_MUTED), (60, 180))
        self.motor.ventana.blit(self.motor.fuentes["sub"].render(f"PISTAS: {self.pistas_restantes}/2", True, COLOR_TEXTO_MUTED), (ANCHO - 160, 145))
        
        # Inventario de modificadores limpio y sin glifos rotos
        ventana_escudos_filtros = f"ESCUDOS: {self.motor.num_escudos}   FILTROS: {self.motor.num_filtros}"
        self.motor.ventana.blit(self.motor.fuentes["sub"].render(ventana_escudos_filtros, True, COLOR_TEXTO_MAIN), (ANCHO - 230, 185))

        # Dibujar contador del reloj de Blitz
        if self.motor.modo_blitz:
            col_r = COLOR_ROJO if self.tiempo_restante <= 15 else COLOR_TEXTO_MAIN
            self.motor.ventana.blit(self.motor.fuentes["grid"].render(f"TIEMPO: {int(self.tiempo_restante)}s", True, col_r), (60, 220))

        # Dibujar Grid de casillas y Teclado inferior
        if self.tablero: 
            self.tablero.dibujar(self.motor.ventana, self.motor.fuentes["grid"])
        self.teclado.dibujar(self.motor.ventana, self.motor.fuentes["key"])

        # Dibujar componentes condicionales según el estado de la partida
        if not self.juego_terminado and self.pistas_restantes > 0: 
            self.btn_pista.dibujar(self.motor.ventana, self.motor.fuentes["btn"])
        
        if self.juego_terminado:
            # Desplegar banner flotante dinámico y habilitar botón de salto
            self.dibujar_notificacion_flotante()
            self.btn_sgte.dibujar(self.motor.ventana, self.motor.fuentes["btn"])
        else:
            # Mostrar instrucciones normales abajo mientras la partida siga corriendo
            sup_m = self.motor.fuentes["sub"].render(self.mensaje.upper(), True, self.color_msg)
            self.motor.ventana.blit(sup_m, sup_m.get_rect(center=(ANCHO//2, 735)))