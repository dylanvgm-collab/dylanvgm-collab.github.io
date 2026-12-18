import math
import os
import random
import sys
import pygame

# Inicialización
pygame.init()
ANCHO, ALTO = 1000, 680
PANTALLA = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Capilla del Señor: Sendero Flotante")
RELOJ = pygame.time.Clock()

# Fuentes
FUENTE_TITULO = pygame.font.SysFont("arial", 42, bold=True)
FUENTE_SUB = pygame.font.SysFont("arial", 22, bold=True)
FUENTE_UI = pygame.font.SysFont("arial", 18)
FUENTE_GRANDE = pygame.font.SysFont("arial", 30, bold=True)

# Colores
BLANCO = (250, 248, 242)
NEGRO = (22, 24, 28)
DORADO = (235, 185, 52)
VERDE_PLAZA = (72, 148, 86)
ROJO_ALERTA = (214, 69, 65)
CELESTE = (115, 185, 235)
GRIS_OSCURO = (38, 42, 50)
GRIS_CLARO = (195, 200, 208)

# Coordenadas isométricas (vista diagonal desde arriba)
ORIGEN_X = ANCHO // 2
ORIGEN_Y = 175
TILE_W = 46
TILE_H = 24


def grid_a_iso(gx, gy, gz=0.0):
    """Convierte coordenadas de grilla (gx, gy) y altura gz a pantalla isométrica."""
    sx = ORIGEN_X + (gx - gy) * TILE_W
    sy = ORIGEN_Y + (gx + gy) * TILE_H - gz
    return sx, sy


def dibujar_rombo_iso(superficie, gx, gy, gz, color_sup, color_lado, grosor_borde=2):
    """Dibuja una plataforma flotante isométrica con volumen."""
    cx, cy = grid_a_iso(gx, gy, gz)
    pts_sup = [
        (cx, cy - TILE_H),
        (cx + TILE_W, cy),
        (cx, cy + TILE_H),
        (cx - TILE_W, cy),
    ]
    espesor = 12
    # Cara lateral izquierda
    lado_izq = [
        (cx - TILE_W, cy),
        (cx, cy + TILE_H),
        (cx, cy + TILE_H + espesor),
        (cx - TILE_W, cy + espesor),
    ]
    # Cara lateral derecha
    lado_der = [
        (cx + TILE_W, cy),
        (cx, cy + TILE_H),
        (cx, cy + TILE_H + espesor),
        (cx + TILE_W, cy + espesor),
    ]

    pygame.draw.polygon(superficie, tuple(max(0, c - 35) for c in color_lado), lado_izq)
    pygame.draw.polygon(superficie, tuple(max(0, c - 15) for c in color_lado), lado_der)
    pygame.draw.polygon(superficie, color_sup, pts_sup)
    if grosor_borde > 0:
        pygame.draw.polygon(superficie, BLANCO, pts_sup, grosor_borde)


def crear_fondo_capilla(nivel_idx):
    """
    Carga 'fondos/nivelX.jpg' o '.png' si existe; si no, genera un fondo
    ilustrado con los sitios históricos de Capilla del Señor para cada nivel.
    """
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fondos")
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        ruta = os.path.join(carpeta, f"nivel{nivel_idx}{ext}")
        if os.path.exists(ruta):
            img = pygame.image.load(ruta).convert()
            img = pygame.transform.smoothscale(img, (ANCHO, ALTO))
            # Oscurecer ligeramente para que resalten las plataformas y el personaje
            velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
            velo.fill((12, 16, 24, 95))
            img.blit(velo, (0, 0))
            return img

    # Fondo generado automáticamente con los lugares pedidos (Plaza San Martín, Parroquia, El Lazareto, Hospital San José, Estación Mitre)
    surf = pygame.Surface((ANCHO, ALTO))
    paletas = [
        ((104, 178, 232), (176, 218, 242), (76, 152, 84), "Plaza San Martín"),
        ((118, 186, 236), (210, 226, 238), (92, 145, 98), "Parroquia"),
        ((130, 176, 214), (226, 205, 178), (110, 138, 92), "El Lazareto"),
        ((96, 168, 212), (185, 224, 218), (64, 142, 112), "Hospital San José"),
        ((215, 118, 78), (246, 186, 112), (68, 92, 74), "Estación Mitre"),
    ]
    c_cielo_arriba, c_cielo_abajo, c_suelo, nombre_escena = paletas[(nivel_idx - 1) % len(paletas)]

    # Degradado de cielo
    horizonte = int(ALTO * 0.58)
    for y in range(horizonte):
        t = y / max(1, horizonte)
        r = int(c_cielo_arriba[0] * (1 - t) + c_cielo_abajo[0] * t)
        g = int(c_cielo_arriba[1] * (1 - t) + c_cielo_abajo[1] * t)
        b = int(c_cielo_arriba[2] * (1 - t) + c_cielo_abajo[2] * t)
        pygame.draw.line(surf, (r, g, b), (0, y), (ANCHO, y))

    # Siluetas de árboles y arquitectura colonial / torre de iglesia
    for x in range(-40, ANCHO + 60, 75):
        copa_y = horizonte - 28 - (abs(x * 13) % 26)
        pygame.draw.rect(surf, (88, 62, 42), (x + 30, copa_y + 12, 12, 34))
        pygame.draw.circle(surf, (48, 112, 62), (x + 36, copa_y + 6), 28)

    # Torre emblemática al fondo
    torre_x = ANCHO // 2 - 260 + (nivel_idx * 110) % 480
    pygame.draw.rect(surf, (232, 222, 202), (torre_x, horizonte - 115, 54, 115))
    pygame.draw.polygon(
        surf,
        (145, 78, 58),
        [(torre_x - 6, horizonte - 115), (torre_x + 27, horizonte - 155), (torre_x + 60, horizonte - 115)],
    )

    # Suelo / paisaje inferior
    pygame.draw.rect(surf, c_suelo, (0, horizonte, ANCHO, ALTO - horizonte))

    # Velo sutil para contraste del juego
    velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    velo.fill((15, 20, 28, 70))
    surf.blit(velo, (0, 0))

    # Etiqueta de postal en esquina inferior izquierda
    etiqueta = FUENTE_UI.render(f"Postal: {nombre_escena}", True, BLANCO)
    pygame.draw.rect(surf, (20, 24, 30), (16, ALTO - 42, etiqueta.get_width() + 20, 30), border_radius=6)
    surf.blit(etiqueta, (26, ALTO - 37))
    return surf


def construir_niveles():
    """Define los 5 niveles con los nombres solicitados y caminos de plataformas flotantes."""
    return [
        {
            "numero": 1,
            "nombre": "Plaza San Martín",
            "dificultad": "Fácil",
            "color_plat": (92, 176, 108),
            "color_lado": (62, 128, 76),
            "pasos": [
                (0, 0, None),
                (1, 0, None),
                (1, 1, "cono"),
                (2, 1, None),
                (2, 2, None),
                (3, 2, "banco"),
                (4, 2, None),
                (4, 3, None),
                (5, 3, "meta"),
            ],
        },
        {
            "numero": 2,
            "nombre": "Parroquia",
            "dificultad": "Normal",
            "color_plat": (118, 168, 214),
            "color_lado": (78, 122, 166),
            "pasos": [
                (0, 0, None),
                (0, 1, "cono"),
                (0, 2, None),
                (1, 2, None),
                (2, 2, "pincho"),
                (2, 3, None),
                (3, 3, None),
                (3, 4, "cono"),
                (4, 4, None),
                (5, 4, None),
                (5, 5, "meta"),
            ],
        },
        {
            "numero": 3,
            "nombre": "El Lazareto",
            "dificultad": "Intermedio",
            "color_plat": (214, 166, 96),
            "color_lado": (162, 120, 62),
            "pasos": [
                (0, 0, None),
                (1, 0, "banco"),
                (2, 0, None),
                (2, 1, None),
                (2, 2, "pincho"),
                (3, 2, None),
                (4, 2, "cono"),
                (4, 3, None),
                (4, 4, None),
                (5, 4, "pincho"),
                (6, 4, None),
                (6, 5, "meta"),
            ],
        },
        {
            "numero": 4,
            "nombre": "Hospital San José",
            "dificultad": "Difícil",
            "color_plat": (88, 186, 174),
            "color_lado": (56, 134, 126),
            "pasos": [
                (0, 0, None),
                (1, 0, "pincho"),
                (1, 1, None),
                (1, 2, "cono"),
                (2, 2, None),
                (3, 2, "pincho"),
                (3, 3, None),
                (4, 3, "banco"),
                (4, 4, None),
                (5, 4, "pincho"),
                (5, 5, None),
                (6, 5, "cono"),
                (7, 5, "meta"),
            ],
        },
        {
            "numero": 5,
            "nombre": "Estación Mitre",
            "dificultad": "Experto",
            "color_plat": (224, 124, 88),
            "color_lado": (168, 84, 58),
            "pasos": [
                (0, 0, None),
                (0, 1, "pincho"),
                (1, 1, None),
                (2, 1, "cono"),
                (2, 2, None),
                (2, 3, "pincho"),
                (3, 3, None),
                (4, 3, "banco"),
                (4, 4, "pincho"),
                (5, 4, None),
                (5, 5, "cono"),
                (6, 5, "pincho"),
                (6, 6, None),
                (7, 6, "meta"),
            ],
        },
    ]


class Juego:
    def __init__(self):
        self.niveles = construir_niveles()
        self.fondos = [crear_fondo_capilla(n["numero"]) for n in self.niveles]
        self.completados = set()
        self.estado = "MENU"  # MENU | JUGANDO | VICTORIA | CAIDA
        self.nivel_actual = 0

        # Estado del personaje en grilla (gx, gy) y caída (z, vz)
        self.gx = 0.0
        self.gy = 0.0
        self.gz = 0.0
        self.vz = 0.0
        self.cayendo = False
        self.invulnerable_timer = 0.0
        self.vidas = 3
        self.tiempo_nivel = 0.0
        self.mensaje_alerta = ""
        self.alerta_timer = 0.0
        self.botones_menu = []

    def iniciar_nivel(self, idx):
        self.nivel_actual = idx
        pasos = self.niveles[idx]["pasos"]
        self.gx, self.gy = float(pasos[0][0]), float(pasos[0][1])
        self.gz = 0.0
        self.vz = 0.0
        self.cayendo = False
        self.invulnerable_timer = 0.0
        self.vidas = 3
        self.tiempo_nivel = 0.0
        self.mensaje_alerta = ""
        self.alerta_timer = 0.0
        self.estado = "JUGANDO"

    def obtener_celdas_validas(self):
        return {(p[0], p[1]): p[2] for p in self.niveles[self.nivel_actual]["pasos"]}

    def intentar_mover(self, dx, dy):
        if self.estado != "JUGANDO" or self.cayendo:
            return

        nuevo_gx = round(self.gx + dx)
        nuevo_gy = round(self.gy + dy)
        celdas = self.obtener_celdas_validas()

        self.gx = float(nuevo_gx)
        self.gy = float(nuevo_gy)

        if (nuevo_gx, nuevo_gy) not in celdas:
            # ¡Tecla incorrecta! No hay plataforma flotante en esa dirección: se cae
            self.cayendo = True
            self.vz = -120.0
            self.mensaje_alerta = "¡Sin plataforma! Te caíste"
            self.alerta_timer = 1.4
            return

        obstaculo = celdas[(nuevo_gx, nuevo_gy)]
        if obstaculo in ("cono", "banco", "pincho") and self.invulnerable_timer <= 0:
            self.vidas -= 1
            self.invulnerable_timer = 1.1
            self.mensaje_alerta = f"¡Obstáculo ({obstaculo})! -1 vida"
            self.alerta_timer = 1.2
            if self.vidas <= 0:
                self.cayendo = True
                self.vz = -90.0
        elif obstaculo == "meta":
            self.completados.add(self.nivel_actual)
            self.estado = "VICTORIA"

    def actualizar(self, dt):
        if self.alerta_timer > 0:
            self.alerta_timer = max(0.0, self.alerta_timer - dt)
        if self.invulnerable_timer > 0:
            self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)

        if self.estado == "JUGANDO":
            self.tiempo_nivel += dt
            if self.cayendo:
                self.gz += self.vz * dt
                self.vz -= 680.0 * dt
                if self.gz < -460:
                    self.estado = "CAIDA"

    def dibujar_obstaculo(self, surf, gx, gy, tipo):
        cx, cy = grid_a_iso(gx, gy, 0.0)
        if tipo == "meta":
            # Bandera / arco de meta dorado
            pygame.draw.line(surf, DORADO, (cx, cy), (cx, cy - 34), 4)
            pygame.draw.polygon(surf, (64, 212, 118), [(cx, cy - 34), (cx + 22, cy - 26), (cx, cy - 18)])
        elif tipo == "cono":
            pygame.draw.polygon(surf, (242, 122, 36), [(cx - 9, cy + 3), (cx, cy - 15), (cx + 9, cy + 3)])
            pygame.draw.line(surf, BLANCO, (cx - 5, cy - 4), (cx + 5, cy - 4), 2)
        elif tipo == "banco":
            pygame.draw.rect(surf, (138, 86, 46), (cx - 12, cy - 8, 24, 9), border_radius=2)
            pygame.draw.line(surf, (92, 56, 30), (cx - 10, cy + 1), (cx - 10, cy + 6), 3)
            pygame.draw.line(surf, (92, 56, 30), (cx + 10, cy + 1), (cx + 10, cy + 6), 3)
        elif tipo == "pincho":
            for offset in (-8, 0, 8):
                pygame.draw.polygon(
                    surf,
                    ROJO_ALERTA,
                    [(cx + offset - 4, cy + 3), (cx + offset, cy - 12), (cx + offset + 4, cy + 3)],
                )

    def dibujar_personaje(self, surf):
        cx, cy = grid_a_iso(self.gx, self.gy, self.gz)
        # Sombra sobre el plano de plataformas si está cayendo
        if self.cayendo:
            sx, sy = grid_a_iso(self.gx, self.gy, 0.0)
            pygame.draw.ellipse(surf, (15, 18, 24), (sx - 12, sy - 5, 24, 10))

        parpadeo = self.invulnerable_timer > 0 and int(self.invulnerable_timer * 16) % 2 == 0
        if parpadeo:
            return

        # Cuerpo ("el muñequito")
        pygame.draw.line(surf, BLANCO, (cx - 5, cy - 6), (cx - 7, cy + 4), 3)
        pygame.draw.line(surf, BLANCO, (cx + 5, cy - 6), (cx + 7, cy + 4), 3)
        pygame.draw.rect(surf, (52, 132, 235), (cx - 7, cy - 20, 14, 15), border_radius=4)
        # Cabeza
        pygame.draw.circle(surf, (252, 214, 176), (cx, cy - 28), 8)
        # Gorra/detalle
        pygame.draw.arc(surf, DORADO, (cx - 8, cy - 36, 16, 10), 0, math.pi, 3)

    def dibujar_menu(self):
        PANTALLA.blit(self.fondos[0], (0, 0))
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((14, 18, 26, 150))
        PANTALLA.blit(velo, (0, 0))

        titulo = FUENTE_TITULO.render("CAPILLA DEL SEÑOR — SENDERO FLOTANTE", True, DORADO)
        sub = FUENTE_SUB.render("Selecciona un nivel para comenzar (Flechas de dirección para avanzar)", True, BLANCO)
        PANTALLA.blit(titulo, titulo.get_rect(center=(ANCHO // 2, 78)))
        PANTALLA.blit(sub, sub.get_rect(center=(ANCHO // 2, 126)))

        self.botones_menu = []
        w_card, h_card = 280, 145
        sep_x, sep_y = 32, 28
        # Fila 1: 3 niveles | Fila 2: 2 niveles centrados
        posiciones = [
            (ANCHO // 2 - (3 * w_card + 2 * sep_x) // 2 + i * (w_card + sep_x), 180) for i in range(3)
        ] + [
            (ANCHO // 2 - (2 * w_card + sep_x) // 2 + j * (w_card + sep_x), 180 + h_card + sep_y) for j in range(2)
        ]

        mouse_pos = pygame.mouse.get_pos()
        for idx, (bx, by) in enumerate(posiciones):
            rect = pygame.Rect(bx, by, w_card, h_card)
            self.botones_menu.append((rect, idx))
            hover = rect.collidepoint(mouse_pos)
            color_bg = (52, 62, 78) if hover else (34, 40, 52)
            borde = DORADO if hover else (110, 122, 142)

            pygame.draw.rect(PANTALLA, color_bg, rect, border_radius=12)
            pygame.draw.rect(PANTALLA, borde, rect, 2 if not hover else 3, border_radius=12)

            nivel = self.niveles[idx]
            estado_txt = "✓ COMPLETADO" if idx in self.completados else nivel["dificultad"].upper()
            estado_col = (92, 224, 128) if idx in self.completados else DORADO

            t1 = FUENTE_SUB.render(f"Nivel {nivel['numero']}", True, BLANCO)
            t2 = FUENTE_UI.render(nivel["nombre"], True, GRIS_CLARO)
            t3 = FUENTE_UI.render(estado_txt, True, estado_col)

            PANTALLA.blit(t1, (bx + 18, by + 16))
            PANTALLA.blit(t2, (bx + 18, by + 52))
            PANTALLA.blit(t3, (bx + 18, by + 104))

    def dibujar_juego(self):
        PANTALLA.blit(self.fondos[self.nivel_actual], (0, 0))
        nivel = self.niveles[self.nivel_actual]
        pasos_ordenados = sorted(nivel["pasos"], key=lambda p: p[0] + p[1])

        # Dibujar plataformas flotantes
        for gx, gy, tipo in pasos_ordenados:
            dibujar_rombo_iso(PANTALLA, gx, gy, 0.0, nivel["color_plat"], nivel["color_lado"])
            if tipo:
                self.dibujar_obstaculo(PANTALLA, gx, gy, tipo)

        # Dibujar personaje
        self.dibujar_personaje(PANTALLA)

        # HUD superior
        panel = pygame.Surface((ANCHO - 32, 64), pygame.SRCALPHA)
        panel.fill((20, 24, 32, 195))
        PANTALLA.blit(panel, (16, 14))

        hud_txt = FUENTE_SUB.render(
            f"Nivel {nivel['numero']}: {nivel['nombre']}   |   Vidas: {self.vidas}   |   Tiempo: {self.tiempo_nivel:.1f}s",
            True,
            BLANCO,
        )
        ayuda_txt = FUENTE_UI.render("[ESC] Menú   [R] Reiniciar   [↑ ↓ ← →] Mover", True, GRIS_CLARO)
        PANTALLA.blit(hud_txt, (32, 24))
        PANTALLA.blit(ayuda_txt, (32, 50))

        # Mensaje de alerta
        if self.alerta_timer > 0 and self.mensaje_alerta:
            alerta = FUENTE_SUB.render(self.mensaje_alerta, True, BLANCO)
            caja = pygame.Rect(0, 0, alerta.get_width() + 28, 38)
            caja.center = (ANCHO // 2, 108)
            pygame.draw.rect(PANTALLA, ROJO_ALERTA, caja, border_radius=8)
            PANTALLA.blit(alerta, alerta.get_rect(center=caja.center))

    def dibujar_fin(self, victoria):
        self.dibujar_juego()
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((12, 15, 22, 175))
        PANTALLA.blit(velo, (0, 0))

        titulo = FUENTE_GRANDE.render(
            "¡Nivel Completado!" if victoria else "¡Te caíste del sendero!",
            True,
            (102, 226, 132) if victoria else ROJO_ALERTA,
        )
        info = FUENTE_SUB.render(
            f"Tiempo: {self.tiempo_nivel:.1f}s  —  [ENTER] Reintentar / Siguiente   [ESC] Selección de Niveles",
            True,
            BLANCO,
        )
        PANTALLA.blit(titulo, titulo.get_rect(center=(ANCHO // 2, ALTO // 2 - 24)))
        PANTALLA.blit(info, info.get_rect(center=(ANCHO // 2, ALTO // 2 + 24)))

    def run(self):
        while True:
            dt = RELOJ.tick(60) / 1000.0
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and self.estado == "MENU":
                    for rect, idx in self.botones_menu:
                        if rect.collidepoint(evento.pos):
                            self.iniciar_nivel(idx)
                            break

                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        self.estado = "MENU"
                    elif self.estado == "JUGANDO":
                        if evento.key == pygame.K_r:
                            self.iniciar_nivel(self.nivel_actual)
                        elif evento.key == pygame.K_UP:
                            self.intentar_mover(-1, 0)
                        elif evento.key == pygame.K_DOWN:
                            self.intentar_mover(1, 0)
                        elif evento.key == pygame.K_LEFT:
                            self.intentar_mover(0, 1)
                        elif evento.key == pygame.K_RIGHT:
                            self.intentar_mover(0, -1)
                    elif self.estado in ("VICTORIA", "CAIDA"):
                        if evento.key in (pygame.K_RETURN, pygame.K_r):
                            if self.estado == "VICTORIA" and self.nivel_actual + 1 < len(self.niveles):
                                self.iniciar_nivel(self.nivel_actual + 1)
                            else:
                                self.iniciar_nivel(self.nivel_actual)

            self.actualizar(dt)

            if self.estado == "MENU":
                self.dibujar_menu()
            elif self.estado == "JUGANDO":
                self.dibujar_juego()
            elif self.estado == "VICTORIA":
                self.dibujar_fin(True)
            elif self.estado == "CAIDA":
                self.dibujar_fin(False)

            pygame.display.flip()


if __name__ == "__main__":
    Juego().run()