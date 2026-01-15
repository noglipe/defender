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

# ICONS
ICON_COIN = Actor('icon_coin')
ICON_GUN = Actor('icon_gun')
ICON_COIN.pos = (30, 30)
ICON_GUN.pos = (WIDTH - 130, 30)
ICON_ENEMY = Actor('icon_enemy')
ICON_ENEMY.pos = (WIDTH / 2 - 20, 30)


#HEROI
HEROI = Actor('soldier1.png', (100, HEIGHT / 2))
HEROI.angle = 0
HEROI.scale = 0.25
direcao = "direita"
direcao = "direita"
balas = []
inimigos = []
blocos = []
ultimo_spawn = 0
ultimo_spawn_bloco = 0
inicio_jogo = 0
pontos = 0
nivel_tiro = 0
pontos = 0
nivel_tiro = 0
custo_upgrades = [600, 1600, 5000]
inimigos_criados_total = 0

# --- LÓGICA DE ANIMAÇÃO ENCADEADA ---

def ir_para_menu():
    global estado
    estado = "MENU"
    sounds.music.play()

    sounds.music.play()

def reiniciar_jogo():
    global pontos, inimigos, balas, inicio_jogo, estado, inimigos_criados_total
    pontos = 0
    inimigos = []
    balas = []
    blocos = []
    inimigos_criados_total = 0
    HEROI.pos = (100, HEIGHT / 2)
    inicio_jogo = time.time()
    estado = "JOGO"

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
            bala.angle = 0 # TIRO SEMPRE PRA DIREITA
            balas.append(bala)
            sounds.laser.play()

    elif estado == "GAME_OVER":
        # Se pressionar U e tiver pontos para o próximo nível
        if key == keys.U:
            global nivel_tiro, custo_upgrades, pontos
            if nivel_tiro < 3:
                custo = custo_upgrades[nivel_tiro]
                if pontos >= custo:
                    # Compra realizada
                    pontos = 0 # Zera os pontos conforme regra
                    nivel_tiro += 1
                    reiniciar_jogo()
        
        # Se pressionar ENTER ou ESPAÇO, reinicia sem comprar
        elif key in (keys.RETURN, keys.SPACE):
            reiniciar_jogo()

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
        for bloco in blocos:
            bloco.draw()
        
        # Pontuação
        ICON_COIN.draw()
        screen.draw.text(f"{pontos}", (60, 18), fontsize=30, color="white", shadow=(1,1), scolor="black")

        # Nivel Arma
        ICON_GUN.draw()
        screen.draw.text(f"LVL {nivel_tiro + 1}", (WIDTH - 90, 18), fontsize=30, color="yellow", shadow=(1,1), scolor="black")

        # Inimigos
        ICON_ENEMY.draw()
        screen.draw.text(f"{len(inimigos)}", (WIDTH / 2 + 10, 18), fontsize=30, color="red", shadow=(1,1), scolor="black")
        
        
        # sounds.music.stop() 

    elif estado == "GAME_OVER":
        screen.clear()
        screen.draw.text("GAME OVER", center=(WIDTH/2, 150), fontsize=60, color="red")
        screen.draw.text(f"PONTOS FINAIS: {pontos}", center=(WIDTH/2, 220), fontsize=40, color="white")
        
        # Verifica se pode comprar upgrade
        pode_comprar = False
        msg_upgrade = "Nivel Maximo de Tiro Alcancado"
        
        if nivel_tiro < 3:
            custo = custo_upgrades[nivel_tiro]
            msg_upgrade = f"Proximo Nivel de Tiro: {nivel_tiro + 1} (Custo: {custo})"
            if pontos >= custo:
                pode_comprar = True
                
        screen.draw.text(msg_upgrade, center=(WIDTH/2, 300), fontsize=30, color="yellow")
        
        if pode_comprar:
            screen.draw.text("[U] COMPRAR MELHORIA E REINICIAR", center=(WIDTH/2, 400), fontsize=30, color="green")
        else:
             if nivel_tiro < 3:
                screen.draw.text("Pontos insuficientes para melhoria", center=(WIDTH/2, 400), fontsize=25, color="gray")

        screen.draw.text("[ENTER] ou [ESPACO] REINICIAR SEM MELHORIA", center=(WIDTH/2, 500), fontsize=25, color="white") 

def update():
    global estado, direcao, ultimo_spawn, inicio_jogo, pontos, ultimo_spawn_bloco, inimigos_criados_total
    
    if estado == "JOGO":
        if inicio_jogo == 0:
            inicio_jogo = time.time()
            
        # --- LÓGICA DE INIMIGOS ---
        # Dificuldade (A cada 10s zumbis chegam mais rapido/frequente)
        tempo_decorrido = time.time() - inicio_jogo
        nivel_dificuldade = int(tempo_decorrido // 10)
        
        # Spawn
        tempo_spawn = max(0.5, 1.5 - (nivel_dificuldade * 0.2))
        
        if time.time() - ultimo_spawn > tempo_spawn:
            # Lógica de Spawn Inimigo (Normal ou Robô)
            threshold_robo = max(2, 10 - int(len(blocos) / 4)) # Min 2, Max 10. Mais caixas = Mais robos.
            inimigos_criados_total += 1
            
            tipo = "zombie"
            if inimigos_criados_total % threshold_robo == 0:
                tipo = "robot"
            
            if tipo == "robot":
                z = Actor('robot.png')
                z.hp = 4
                z.tipo = "robot"
            else:
                z = Actor('zombie.png')
                z.hp = 1
                z.tipo = "zombie"
            
            z.scale = 0.25
            
            # Spawn sempre na direita (WIDTH + 40), altura aleatoria (respeitando menu top)
            z.pos = (WIDTH + 40, random.randint(60 + 40, HEIGHT - 40))
                
            inimigos.append(z)
            ultimo_spawn = time.time()
            
        # --- LÓGICA DE BLOCOS (PONTOS >= 200) ---
        if pontos >= 200:
            # Spawna novos blocos se < 20 e passou tempo
            # Intervalo aleatório entre spawns de caixas
            if len(blocos) < 20 and time.time() - ultimo_spawn_bloco > random.randint(3, 8):
                qtd = random.randint(1, 2)
                for _ in range(qtd):
                    if len(blocos) >= 20: break
                    
                    b = Actor('box.png')
                    b.scale = 0.5
                    b.hp = 10 # HP da caixa
                    
                    # Posicao aleatoria, respeitando margem esquerda (120) e top (60)
                    while True:
                        bx = random.randint(120, WIDTH - 50)
                        by = random.randint(80, HEIGHT - 50)
                        b.pos = (bx, by)
                        
                        # Evita spawnar muito perto do heroi
                        if b.distance_to(HEROI) > 100:
                            break
                            
                    blocos.append(b)
                ultimo_spawn_bloco = time.time()
            
        # Mover Inimigos
        velocidade_zumbi = 0.5 + (nivel_dificuldade * 0.5)
        for z in inimigos:
            z.velocidade = velocidade_zumbi
            z.angle = z.angle_to(HEROI.pos)
            # Mover em direção ao heroi
            dx_z = HEROI.x - z.x
            dy_z = HEROI.y - z.y
            dist = math.sqrt(dx_z**2 + dy_z**2)
            
            if dist > 0:
                # Movimento Eixo X
                old_x = z.x
                z.x += (dx_z / dist) * velocidade_zumbi
                # Colisão Inimigo -> Bloco (Eixo X)
                for b in blocos:
                    if z.colliderect(b):
                        z.x = old_x # Cancela movimento X se bater
                        
                # Movimento Eixo Y
                old_y = z.y
                z.y += (dy_z / dist) * velocidade_zumbi
                # Colisão Inimigo -> Bloco (Eixo Y)
                for b in blocos:
                    if z.colliderect(b):
                        z.y = old_y # Cancela movimento Y se bater
            
            # Animação Zumbi / Robô
            if z.tipo == 'robot':
                if int(time.time() * 5) % 2 == 0:
                    z.image = 'robot.png'
                else:
                    z.image = 'robot_stand.png'
            else:
                if int(time.time() * 5) % 2 == 0:
                    z.image = 'zombie.png'
                else:
                    z.image = 'zombie_stand.png'
            z.scale = 0.25

            if HEROI.colliderect(z):
                # Fim de jogo, vai para tela de upgrade/gameover
                sounds.jingles_sax07.play()
                estado = "GAME_OVER"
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
            # Tenta mover X
            old_x = HEROI.x
            HEROI.x += dx * velocidade
            for b in blocos:
                if HEROI.colliderect(b):
                    HEROI.x = old_x
            
            # Tenta mover Y
            old_y = HEROI.y
            HEROI.y += dy * velocidade
            for b in blocos:
                if HEROI.colliderect(b):
                    HEROI.y = old_y
            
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
        velocidade_bala = 1.5 + (nivel_tiro * 2) # Base 1.5, +2 por nivel
        for bala in balas[:]:
            rad = math.radians(bala.angle)
            bala.x += math.cos(rad) * velocidade_bala
            bala.y -= math.sin(rad) * velocidade_bala
            
            if bala.x < 0 or bala.x > WIDTH or bala.y < 0 or bala.y > HEIGHT:
                balas.remove(bala)
                continue
            
            # Define Dano da Bala
            dano = 1
            if nivel_tiro == 1: dano = 1.5
            elif nivel_tiro == 2: dano = 2
            elif nivel_tiro >= 3: dano = 3

            # Colisão Bala -> Inimigo
            for z in inimigos:
                if bala.colliderect(z):
                    if bala in balas: balas.remove(bala)
                    
                    z.hp -= dano
                    if z.hp <= 0:
                        if z in inimigos: inimigos.remove(z)
                        # Pontos: Robo da mais pontos? Vamos por padrao
                        if z.tipo == "robot":
                            pontos += 50
                        else:
                            pontos += 10 + int(z.velocidade * 10)
                        sounds.explosion.play()
                    else:
                        sounds.block_hit.play() # Som de hit metálico se não morrer? Ou nada? O usuario nao pediu, mas vamos deixar sem som hit inimigo por enquanto ou usar block_hit pra robot? Deixar padrao.
                        
                    break
            
            # Colisão Bala -> Bloco
            for b in blocos:
                if bala.colliderect(b):
                    if bala in balas: balas.remove(bala)
                    
                    b.hp -= dano
                    if b.hp <= 0:
                        if b in blocos: blocos.remove(b)
                        sounds.explosion.play()
                    else:
                        sounds.block_hit.play()
                    break


# Inicia o processo
iniciar_intro()

pgzrun.go()