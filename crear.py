import pygame
import sys
import random

pygame.init()

# Pantalla
ANCHO_TOTAL, ALTO = 1000, 500
ANCHO_JUEGO = 800
pantalla = pygame.display.set_mode((ANCHO_TOTAL, ALTO))
pygame.display.set_caption("🐛 Carrera de Gusanos - 3 Jugadores")

# Colores
VERDE = (0, 255, 0)
ROJO = (255, 0, 0)
AZUL = (0, 120, 255)
GRIS = (100, 100, 100)
FONDO = (30, 30, 30)
BLANCO = (255, 255, 255)

# Fuente
fuente = pygame.font.SysFont(None, 36)
titulo = pygame.font.SysFont(None, 48)

velocidad = 5
retroceso = 10

def crear_gusanos():
    return (
        pygame.Rect(50, 100, 40, 30),
        pygame.Rect(50, 250, 40, 30),
        pygame.Rect(50, 400, 40, 30)
    )

def crear_obstaculos():
    obstaculos = []
    intentos = 0
    max_obstaculos = 30
    zonas_seguras = [
        pygame.Rect(50, 100, 40, 30),
        pygame.Rect(50, 250, 40, 30),
        pygame.Rect(50, 400, 40, 30)
    ]
    while len(obstaculos) < max_obstaculos and intentos < 300:
        x = random.randint(100, ANCHO_JUEGO - 60)
        y = random.randint(50, ALTO - 50)
        nuevo = pygame.Rect(x, y, 30, 30)
        if not any(nuevo.colliderect(o) for o in obstaculos) and not any(nuevo.colliderect(z) for z in zonas_seguras):
            obstaculos.append(nuevo)
        intentos += 1
    return obstaculos

def mover_pc(gusano_pc, obstaculos):
    # Escanear adelante
    vision = 100
    area_frontal = pygame.Rect(gusano_pc.x + gusano_pc.width, gusano_pc.y, vision, gusano_pc.height)
    hay_obstaculo = any(area_frontal.colliderect(o) for o in obstaculos)

    if not hay_obstaculo:
        gusano_pc.x += velocidad
        return

    # Opciones de movimiento ordenadas por prioridad
    opciones = [
        (velocidad, -velocidad),  # diagonal arriba
        (velocidad, velocidad),   # diagonal abajo
        (0, -velocidad),          # arriba
        (0, velocidad),           # abajo
        (-retroceso, 0)           # retroceso
    ]

    for dx, dy in opciones:
        nueva_pos = gusano_pc.move(dx, dy)
        if 0 < nueva_pos.y < ALTO - gusano_pc.height and not any(nueva_pos.colliderect(o) for o in obstaculos):
            gusano_pc.x += dx
            gusano_pc.y += dy
            return

    # Si no encuentra salida, intenta avanzar igual
    gusano_pc.x += velocidad

def mostrar_menu_final(texto):
    while True:
        pantalla.fill(FONDO)
        mensaje = titulo.render(texto, True, BLANCO)
        reiniciar = fuente.render("Presiona R para reiniciar", True, BLANCO)
        salir = fuente.render("Presiona ESC para salir", True, BLANCO)

        pantalla.blit(mensaje, (ANCHO_TOTAL // 2 - mensaje.get_width() // 2, 150))
        pantalla.blit(reiniciar, (ANCHO_TOTAL // 2 - reiniciar.get_width() // 2, 250))
        pantalla.blit(salir, (ANCHO_TOTAL // 2 - salir.get_width() // 2, 300))
        pygame.display.flip()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_r:
                    return True
                elif evento.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

def jugar():
    gusano1, gusano2, gusano_pc = crear_gusanos()
    obstaculos = crear_obstaculos()
    reloj = pygame.time.Clock()

    while True:
        pantalla.fill(FONDO)

        # HUD
        pygame.draw.rect(pantalla, AZUL, (ANCHO_JUEGO, 0, 200, ALTO))
        pantalla.blit(fuente.render("Jugador 1: WASD", True, BLANCO), (820, 50))
        pantalla.blit(fuente.render("Jugador 2: Flechas", True, BLANCO), (820, 100))
        pantalla.blit(fuente.render("Jugador 3: PC", True, BLANCO), (820, 150))

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        teclas = pygame.key.get_pressed()

        # Jugador 1
        if teclas[pygame.K_w]: gusano1.y -= velocidad
        if teclas[pygame.K_s]: gusano1.y += velocidad
        if teclas[pygame.K_a]: gusano1.x -= velocidad
        if teclas[pygame.K_d]: gusano1.x += velocidad

        # Jugador 2
        if teclas[pygame.K_UP]: gusano2.y -= velocidad
        if teclas[pygame.K_DOWN]: gusano2.y += velocidad
        if teclas[pygame.K_LEFT]: gusano2.x -= velocidad
        if teclas[pygame.K_RIGHT]: gusano2.x += velocidad

        # Jugador PC
        mover_pc(gusano_pc, obstaculos)

        # Colisiones
        for obstaculo in obstaculos:
            if gusano1.colliderect(obstaculo): gusano1.x -= retroceso
            if gusano2.colliderect(obstaculo): gusano2.x -= retroceso

        # Límites
        for g in [gusano1, gusano2, gusano_pc]:
            g.clamp_ip(pygame.Rect(0, 0, ANCHO_JUEGO, ALTO))

        # Dibujar
        pygame.draw.rect(pantalla, VERDE, gusano1)
        pygame.draw.rect(pantalla, ROJO, gusano2)
        pygame.draw.rect(pantalla, BLANCO, gusano_pc)
        for obstaculo in obstaculos:
            pygame.draw.rect(pantalla, GRIS, obstaculo)

        # Ganador
        if gusano1.x + gusano1.width >= ANCHO_JUEGO:
            return "¡Jugador 1 gana!"
        elif gusano2.x + gusano2.width >= ANCHO_JUEGO:
            return "¡Jugador 2 gana!"
        elif gusano_pc.x + gusano_pc.width >= ANCHO_JUEGO:
            return "¡La PC gana!"

        pygame.display.update()
        reloj.tick(60)

# Bucle principal
while True:
    resultado = jugar()
    if not mostrar_menu_final(resultado):
        break