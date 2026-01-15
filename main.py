import pgzrun
import sys
import os
import math
import random
import time



# JANELA
WIDTH = 800
HEIGHT = 600
TITLE = "Defensor"
os.environ['SDL_VIDEO_CENTERED'] = '1'

# ESTADO DO JOGO
estado = "JOGO"
indice_menu = 0
music_play = True

# Opções menu
opcoes_texto = ["INICIAR JOGO", "MÚSICA: ON", "SAIR"]

# --- CONFIGURAÇÕES DE ATORES ---
#LOGO
LOGO = Actor("logo_intro.png")
LOGO.pos = (WIDTH/2, HEIGHT/2)
LOGO.opacity = 0 

#HEROI
#HEROI
HEROI = Actor('soldier1.png', (WIDTH / 2, HEIGHT / 2))
HEROI.angle = 0
HEROI.scale = 0.25
direcao = "direita"
direcao = "direita"
balas = []
inimigos = []
ultimo_spawn = 0
ultimo_spawn = 0
inicio_jogo = 0
pontos = 0

# --- LÓGICA DE ANIMAÇÃO ENCADEADA ---

def ir_para_menu():
    global estado
    estado = "MENU"
    sounds.music.play()

def reiniciar_jogo():
    global pontos, inimigos, balas, inicio_jogo
    pontos = 0
    inimigos = []
    balas = []
    HEROI.pos = (WIDTH / 2, HEIGHT / 2)
    inicio_jogo = time.time()
    sounds.jingles_sax07.play()

def iniciar_intro():
    if estado == "INTRO":
        sounds.intro.play()
        animate(LOGO, opacity=1, duration=6, tween='decelerate', on_finished=ir_para_menu)


# ==========================================
# LÓGICA DO MENU E CONTROLES
# ==========================================

def on_key_down(key):
    global indice_menu, estado, music_play

    if estado == "MENU":

        # --- NAVEGAÇÃO (CIMA / BAIXO) ---
        if key == keys.UP:
            indice_menu -= 1
            if indice_menu < 0:
                INDICE_MENU = 2
        
        elif key == keys.DOWN:
            indice_menu += 1
            if indice_menu > 2:
                INDICE_MENU = 0
        
        elif key in (keys.RETURN, keys.SPACE, keys.KP_ENTER):

            # OPÇÃO 0: INICIAR
            if indice_menu == 0:
                estado = "JOGO"
                print("Iniciar jogo")

            # OPÇÃO 1: MÚSICA
            elif indice_menu == 1:
                music_play = not music_play

                if music_play:
                    opcoes_texto[1] = "MÚSICA: ON"
                    sounds.music.play()
                else:
                    opcoes_texto[1] = "MÚSICA: OFF"
                    sounds.music.stop()
        
            # OPÇÃO 2: SAIR
            elif indice_menu == 2:
                sys.exit()

    elif estado == "JOGO":
        if key == keys.SPACE:
            bala = Actor('laserpurple.png')
            bala.pos = HEROI.pos
            bala.angle = HEROI.angle
            balas.append(bala)
            sounds.laser.play()

def draw():
    screen.clear()

    if estado == "INTRO":
        screen.fill((0,0,0))
        LOGO.draw()

    elif estado == "MENU":
        screen.blit("menu.png", (0, 0))
        screen.draw.text("DEFENSOR", center=(WIDTH/2, 150), fontsize=80, color="orange", shadow=(2,2), scolor="black")
        
        for i in range(3):
            if i == indice_menu:
                cor = "yellow"
                texto_exibido = f"> {opcoes_texto[i]} <"
            else:
                cor = "white"
                texto_exibido = opcoes_texto[i]
            
            screen.draw.text(texto_exibido, center=(WIDTH/2, 300 + (i * 60)), fontsize=40, color=cor)

        screen.draw.text("Use SETAS para mover e ENTER para selecionar", center=(WIDTH/2, HEIGHT-30), fontsize=20, color="gray")

    elif estado == "JOGO":
        screen.clear()
        HEROI.draw()
        for bala in balas:
            bala.draw()
        for inimigo in inimigos:
            inimigo.draw()
        
        # Pontuação
        screen.draw.text(f"PONTOS: {pontos}", (10, 10), fontsize=30, color="white", shadow=(1,1), scolor="black")
        
        # sounds.music.stop() 

def update():
    global estado, direcao, ultimo_spawn, inicio_jogo, pontos
    
    if estado == "JOGO":
        if inicio_jogo == 0:
            inicio_jogo = time.time()
            
        # --- LÓGICA DE INIMIGOS ---
        # Dificuldade (A cada 90s zumbis chegam mais rapido/frequente)
        tempo_decorrido = time.time() - inicio_jogo
        nivel_dificuldade = int(tempo_decorrido // 90)
        
        # Spawn
        tempo_spawn = max(0.5, 1.5 - (nivel_dificuldade * 0.2))
        
        if time.time() - ultimo_spawn > tempo_spawn:
            borda = random.randint(0, 3) # 0:cima, 1:baixo, 2:esq, 3:dir
            z = Actor('zombie.png')
            z.scale = 0.25
            
            if borda == 0: # Cima
                z.pos = (random.randint(0, WIDTH), -40)
            elif borda == 1: # Baixo
                z.pos = (random.randint(0, WIDTH), HEIGHT + 40)
            elif borda == 2: # Esq
                z.pos = (-40, random.randint(0, HEIGHT))
            elif borda == 3: # Dir
                z.pos = (WIDTH + 40, random.randint(0, HEIGHT))
                
            inimigos.append(z)
            ultimo_spawn = time.time()
            
        # Mover Inimigos
        velocidade_zumbi = 1 + (nivel_dificuldade * 0.2)
        for z in inimigos:
            z.velocidade = velocidade_zumbi
            z.angle = z.angle_to(HEROI.pos)
            # Mover em direção ao heroi
            dx_z = HEROI.x - z.x
            dy_z = HEROI.y - z.y
            dist = math.sqrt(dx_z**2 + dy_z**2)
            
            if dist > 0:
                z.x += (dx_z / dist) * velocidade_zumbi
                z.y += (dy_z / dist) * velocidade_zumbi
            
            # Animação Zumbi
            if int(time.time() * 5) % 2 == 0:
                z.image = 'zombie.png'
            else:
                z.image = 'zombie_stand.png'
            z.scale = 0.25

            if HEROI.colliderect(z):
                reiniciar_jogo()
                return

        # Movimentação Heroi
        dx = 0
        dy = 0
        velocidade = 4
        
        if keyboard.left: 
            dx = -1
            direcao = "esquerda"
        
        if keyboard.right: 
            dx = 1
            direcao = "direita"

        if keyboard.up: 
            dy = -1
            direcao = "cima"

        if keyboard.down: 
            dy = 1
            direcao = "baixo"
        
        if dx != 0 or dy != 0:
            HEROI.x += dx * velocidade
            HEROI.y += dy * velocidade
            
            if direcao == "direita":
                HEROI.angle = 0
            elif direcao == "esquerda":
                HEROI.angle = 180
            elif direcao == "cima":
                HEROI.angle = 90
            elif direcao == "baixo":
                HEROI.angle = 270
            
            # Animação de caminhada
            if int(time.time() * 5) % 2 == 0:
                HEROI.image = 'soldier1.png'
            else:
                HEROI.image = 'soldier_stand.png'
                
            HEROI.scale = 0.25 # Garante escala na animação
        else:
            HEROI.image = 'soldier1.png'
            HEROI.scale = 0.25

        # Limites (Aplica sempre)
        margem = 20
        if HEROI.x < margem: HEROI.x = margem
        if HEROI.x > WIDTH - margem: HEROI.x = WIDTH - margem
        if HEROI.y < margem: HEROI.y = margem
        if HEROI.y > HEIGHT - margem: HEROI.y = HEIGHT - margem

        # Balas
        velocidade_bala = 3
        for bala in balas[:]:
            rad = math.radians(bala.angle)
            bala.x += math.cos(rad) * velocidade_bala
            bala.y -= math.sin(rad) * velocidade_bala
            
            if bala.x < 0 or bala.x > WIDTH or bala.y < 0 or bala.y > HEIGHT:
                balas.remove(bala)
                continue
            
            # Colisão Bala -> Inimigo
            for z in inimigos:
                if bala.colliderect(z):
                    if z in inimigos: inimigos.remove(z)
                    if bala in balas: balas.remove(bala)
                    pontos += int(z.velocidade)
                    sounds.explosion.play()
                    break


# Inicia o processo
iniciar_intro()

pgzrun.go()