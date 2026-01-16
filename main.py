# -*- coding: utf-8 -*-
import math
import random
import pgzrun

# --- CONFIGURACOES DA JANELA ---
WIDTH = 800
HEIGHT = 600
TITLE = "Defender"

# --- ESTADO DO JOGO ---
estado = "INTRO"
indice_menu = 0
music_play = True
tempo_total = 0.0

# Opcoes do menu
# Strings com caracteres especiais escapados para evitar erro de encoding no Windows (CP1252)
opcoes_texto = ["INICIAR JOGO", "M\u00DASICA: ON", "SAIR"]

# --- CONFIGURACOES DOS ATORES ---
# Logotipo
logo = Actor("logo_intro.png")
logo.pos = (WIDTH / 2, HEIGHT / 2)
logo.opacity = 0

# Icones
icon_coin = Actor('icon_coin')
icon_gun = Actor('icon_gun')
icon_coin.pos = (30, 30)
icon_gun.pos = (WIDTH - 130, 30)

icon_enemy = Actor('icon_enemy')
icon_enemy.pos = (WIDTH / 2 - 50, 30)

# Heroi
heroi = Actor('soldier1.png', (100, HEIGHT / 2))
heroi.angle = 0
heroi.scale = 0.25
direcao = "direita"

balas = []
inimigos = []
blocos = []

ultimo_spawn = 0
ultimo_spawn_bloco = 0
inicio_jogo = 0

pontos = 0
nivel_tiro = 0
inimigos_criados_total = 0

custo_upgrades = [600, 1600, 5000]


# --- LOGICA DE ANIMACAO ENCADEADA ---

def ir_para_menu():
    """Transicao para o menu principal."""
    global estado
    estado = "MENU"
    sounds.defender.play(-1)


def reiniciar_jogo():
    """Reinicia as variaveis do jogo para uma nova partida."""
    global pontos, inimigos, balas, blocos, inicio_jogo, estado, inimigos_criados_total
    pontos = 0
    inimigos = []
    balas = []
    blocos = []
    inimigos_criados_total = 0
    heroi.pos = (100, HEIGHT / 2)
    inicio_jogo = tempo_total
    estado = "JOGO"


def iniciar_intro():
    """Inicia a sequencia de introducao."""
    if estado == "INTRO":
        sounds.intro.play()
        animate(logo, opacity=1, duration=6, tween='decelerate', on_finished=ir_para_menu)


# ==========================================
# LOGICA DO MENU E CONTROLES
# ==========================================

def on_key_down(key):
    global indice_menu, estado, music_play, nivel_tiro, pontos

    if estado == "MENU":

        # --- NAVEGACAO (CIMA / BAIXO) ---
        if key == keys.UP:
            indice_menu -= 1
            if indice_menu < 0:
                indice_menu = 2

        elif key == keys.DOWN:
            indice_menu += 1
            if indice_menu > 2:
                indice_menu = 0

        elif key in (keys.RETURN, keys.SPACE, keys.KP_ENTER):

            # OPCAO 0: INICIAR
            if indice_menu == 0:
                estado = "JOGO"
                print("Iniciar jogo")

            # OPCAO 1: MUSICA
            elif indice_menu == 1:
                music_play = not music_play

                if music_play:
                    opcoes_texto[1] = "M\u00DASICA: ON"
                    sounds.defender.play(-1)
                else:
                    opcoes_texto[1] = "M\u00DASICA: OFF"
                    sounds.defender.stop()

            # OPCAO 2: SAIR
            elif indice_menu == 2:
                raise SystemExit

    elif estado == "JOGO":
        if key == keys.SPACE:
            # Verificacao de limite de balas na tela conforme o nivel
            limite_balas = 3
            if nivel_tiro == 1:
                limite_balas = 6
            elif nivel_tiro >= 2:
                limite_balas = 10
            
            if len(balas) < limite_balas:
                bala = Actor('laserpurple.png')
                bala.pos = heroi.pos
                # Tiro sempre para a direita
                bala.angle = 0
                balas.append(bala)
                sounds.laser.play()

    elif estado == "GAME_OVER":
        # Se pressionar U e tiver pontos para o proximo nivel
        if key == keys.U:
            if nivel_tiro < 3:
                custo = custo_upgrades[nivel_tiro]
                if pontos >= custo:
                    # Compra realizada
                    pontos = 0
                    nivel_tiro += 1
                    reiniciar_jogo()

        # Se pressionar M para Maximizar (vai direto para o nivel 3)
        elif key == keys.M:
            # So faz sentido se tiver pelo menos 2 niveis para pular ou ir direto
            if nivel_tiro < 2:
                # Calcula custo acumulado ate o nivel 3
                custo_total = sum(custo_upgrades[nivel_tiro:])

                if pontos >= custo_total:
                    pontos = 0
                    nivel_tiro = 3
                    reiniciar_jogo()

        # Se pressionar ENTER, reinicia sem comprar
        elif key in (keys.RETURN, keys.KP_ENTER):
            reiniciar_jogo()

        elif key == keys.ESCAPE:
            raise SystemExit


def draw():
    screen.clear()

    if estado == "INTRO":
        screen.fill((0, 0, 0))
        logo.draw()

    elif estado == "MENU":
        screen.blit("menu.png", (0, 0))
        screen.draw.text("DEFENSOR", center=(WIDTH / 2, 150), fontsize=80, color="orange", shadow=(2, 2), scolor="black")

        for i in range(3):
            if i == indice_menu:
                cor = "yellow"
                texto_exibido = f"> {opcoes_texto[i]} <"
            else:
                cor = "white"
                texto_exibido = opcoes_texto[i]

            screen.draw.text(texto_exibido, center=(WIDTH / 2, 300 + (i * 60)), fontsize=40, color=cor)

        screen.draw.text("Use SETAS para mover e ENTER para selecionar", center=(WIDTH / 2, HEIGHT - 30), fontsize=20, color="gray")

    elif estado == "JOGO":
        screen.clear()
        heroi.draw()
        for bala in balas:
            bala.draw()
        for inimigo in inimigos:
            inimigo.draw()
        for bloco in blocos:
            bloco.draw()

        # Pontuacao
        icon_coin.draw()
        screen.draw.text(f"{pontos}", (60, 18), fontsize=30, color="white", shadow=(1, 1), scolor="black")

        # Nivel da Arma
        icon_gun.draw()
        screen.draw.text(f"LVL {nivel_tiro + 1}", (WIDTH - 90, 18), fontsize=30, color="yellow", shadow=(1, 1), scolor="black")

        # Inimigos
        icon_enemy.draw()
        screen.draw.text(f"{len(inimigos)}", (WIDTH / 2 - 20, 18), fontsize=30, color="red", shadow=(1, 1), scolor="black")

        # Contagem de Caixas
        box_icon = Actor('box.png')
        box_icon.scale = 0.3
        box_icon.pos = (WIDTH / 2 + 50, 30)
        box_icon.draw()
        screen.draw.text(f"{len(blocos)}", (WIDTH / 2 + 80, 18), fontsize=30, color="white", shadow=(1, 1), scolor="black")

    elif estado == "GAME_OVER":
        screen.clear()
        screen.draw.text("GAME OVER", center=(WIDTH / 2, 150), fontsize=60, color="red")
        screen.draw.text(f"PONTOS FINAIS: {pontos}", center=(WIDTH / 2, 220), fontsize=40, color="white")

        # Verifica se pode comprar upgrade
        pode_comprar = False
        msg_upgrade = "N\u00EDvel M\u00E1ximo de Tiro Alcan\u00E7ado"

        if nivel_tiro < 3:
            custo = custo_upgrades[nivel_tiro]
            msg_upgrade = f"[U] Pr\u00F3ximo N\u00EDvel: {nivel_tiro + 1} (Custo: {custo})"
            if pontos >= custo:
                pode_comprar = True

        screen.draw.text(msg_upgrade, center=(WIDTH / 2, 300), fontsize=30, color="yellow")

        # Opcao de Maximizacao
        if nivel_tiro < 2:
            custo_max = sum(custo_upgrades[nivel_tiro:])
            msg_max = f"[M] N\u00EDvel M\u00E1ximo (Custo: {custo_max})"
            cor_max = "gray"
            if pontos >= custo_max:
                cor_max = "orange"
            screen.draw.text(msg_max, center=(WIDTH / 2, 350), fontsize=30, color=cor_max)

        if pode_comprar:
            screen.draw.text("Pressione a tecla indicada para comprar", center=(WIDTH / 2, 450), fontsize=25, color="green")
        else:
            if nivel_tiro < 3:
                screen.draw.text("Pontos insuficientes para melhoria", center=(WIDTH / 2, 450), fontsize=25, color="gray")

        screen.draw.text("[ENTER] REINICIAR SEM MELHORIA", center=(WIDTH / 2, 530), fontsize=25, color="white")
        screen.draw.text("[ESC] SAIR", center=(WIDTH / 2, 570), fontsize=20, color="red")


def update(dt):
    global estado, direcao, ultimo_spawn, inicio_jogo, pontos, ultimo_spawn_bloco, inimigos_criados_total, tempo_total

    tempo_total += dt

    if estado == "JOGO":
        if inicio_jogo == 0:
            inicio_jogo = tempo_total

        # --- LOGICA DE INIMIGOS ---
        # Dificuldade (A cada 10s zumbis chegam mais rapido/frequente)
        tempo_decorrido_jogo = tempo_total - inicio_jogo
        nivel_dificuldade = int(tempo_decorrido_jogo // 10)

        # Surgimento (Spawn)
        tempo_spawn = max(0.5, 1.5 - (nivel_dificuldade * 0.2))

        if tempo_total - ultimo_spawn > tempo_spawn:
            # Logica de surgimento de inimigo (Normal ou Robo)
            inimigos_criados_total += 1
            tipo = "zombie"

            if len(blocos) > 10:
                tipo = "robot"  # So robos
            elif len(blocos) > 7:
                if inimigos_criados_total % 3 == 0:
                    tipo = "robot"  # A cada 3
            else:
                if inimigos_criados_total % 9 == 0:
                    tipo = "robot"  # A cada 9

            if tipo == "robot":
                z = Actor('robot.png')
                z.hp = 8
                z.tipo = "robot"
            else:
                z = Actor('zombie.png')
                z.hp = 4
                z.tipo = "zombie"

            z.scale = 0.25

            # Surgimento sempre na direita (WIDTH + 40), altura aleatoria (respeitando menu top)
            z.pos = (WIDTH + 40, random.randint(60 + 40, HEIGHT - 40))

            inimigos.append(z)
            ultimo_spawn = tempo_total

        # --- LOGICA DE BLOCOS (PONTOS >= 200) ---
        if pontos >= 200:
            # Define limite de caixas baseado no nivel
            limite_caixas = 7
            if nivel_tiro == 1: # Nivel 2
                limite_caixas = 10
            elif nivel_tiro == 2: # Nivel 3
                limite_caixas = 15
            elif nivel_tiro >= 3: # Nivel 4
                limite_caixas = 200 # "Infinito" na pratica

            # Spawna novos blocos se nao atingiu o limite e passou tempo
            if len(blocos) < limite_caixas and tempo_total - ultimo_spawn_bloco > random.randint(3, 8):
                qtd = random.randint(1, 2)
                for _ in range(qtd):
                    if len(blocos) >= limite_caixas:
                        break

                    b = Actor('box.png')
                    b.scale = 0.5
                    b.tipo = "box"
                    b.hp_max = 20  # HP Maximo para calculo de opacidade
                    b.hp = 20      # HP Base (Referencia: Dano Base=2 -> 10 Tiros)

                    # Posicao aleatoria, respeitando margem esquerda (120) e top (80)
                    tentativas = 0
                    while tentativas < 50:
                        bx = random.randint(120, WIDTH - 50)
                        by = random.randint(80, HEIGHT - 50)
                        b.pos = (bx, by)

                        # Evita spawnar muito perto do heroi
                        if b.distance_to(heroi) > 100:
                            # Verifica sobreposicao com outros blocos
                            sobrepoe = False
                            for outro_bloco in blocos:
                                if b.colliderect(outro_bloco):
                                    sobrepoe = True
                                    break

                            if not sobrepoe:
                                blocos.append(b)
                                break
                        tentativas += 1

                ultimo_spawn_bloco = tempo_total

        # Mover Inimigos
        velocidade_zumbi = 0.5 + (nivel_dificuldade * 0.5)
        for z in inimigos:
            z.velocidade = velocidade_zumbi
            z.angle = z.angle_to(heroi.pos)
            # Mover em direcao ao heroi
            dx_z = heroi.x - z.x
            dy_z = heroi.y - z.y
            dist = math.sqrt(dx_z**2 + dy_z**2)

            if dist > 0:
                # Movimento Eixo X
                old_x = z.x
                z.x += (dx_z / dist) * velocidade_zumbi
                # Colisao Inimigo -> Bloco (Eixo X)
                for b in blocos:
                    if z.colliderect(b):
                        z.x = old_x
                        # Tenta contornar via Y
                        if z.y < heroi.y:
                            z.y += velocidade_zumbi
                        else:
                            z.y -= velocidade_zumbi

                # Movimento Eixo Y
                old_y = z.y
                z.y += (dy_z / dist) * velocidade_zumbi
                # Colisao Inimigo -> Bloco (Eixo Y)
                for b in blocos:
                    if z.colliderect(b):
                        z.y = old_y
                        # Tenta contornar via X
                        if z.x < heroi.x:
                            z.x += velocidade_zumbi
                        else:
                            z.x -= velocidade_zumbi

            # Animacao Zumbi / Robo
            if z.tipo == 'robot':
                if int(tempo_total * 5) % 2 == 0:
                    z.image = 'robot.png'
                else:
                    z.image = 'robot_stand.png'
            else:
                if int(tempo_total * 5) % 2 == 0:
                    z.image = 'zombie.png'
                else:
                    z.image = 'zombie_stand.png'
            z.scale = 0.25

            if heroi.colliderect(z):
                # Fim de jogo
                sounds.jingles_sax07.play()
                estado = "GAME_OVER"
                return

        # Movimentacao Heroi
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
            old_x = heroi.x
            heroi.x += dx * velocidade
            for b in blocos:
                if heroi.colliderect(b):
                    heroi.x = old_x

            # Tenta mover Y
            old_y = heroi.y
            heroi.y += dy * velocidade
            for b in blocos:
                if heroi.colliderect(b):
                    heroi.y = old_y

            if direcao == "direita":
                heroi.angle = 0
            elif direcao == "esquerda":
                heroi.angle = 180
            elif direcao == "cima":
                heroi.angle = 90
            elif direcao == "baixo":
                heroi.angle = 270

            # Animacao de caminhada
            if int(tempo_total * 5) % 2 == 0:
                heroi.image = 'soldier1.png'
            else:
                heroi.image = 'soldier_stand.png'

            heroi.scale = 0.25
        else:
            heroi.image = 'soldier1.png'
            heroi.scale = 0.25

        # Limites (Aplica sempre)
        margem = 20
        if heroi.x < margem:
            heroi.x = margem
        if heroi.x > WIDTH - margem:
            heroi.x = WIDTH - margem
        if heroi.y < margem:
            heroi.y = margem
        if heroi.y > HEIGHT - margem:
            heroi.y = HEIGHT - margem

        # Balas
        velocidade_bala = 10 + (nivel_tiro * 2)
        for bala in balas[:]:
            rad = math.radians(bala.angle)
            bala.x += math.cos(rad) * velocidade_bala
            bala.y -= math.sin(rad) * velocidade_bala

            if bala.x < 0 or bala.x > WIDTH or bala.y < 0 or bala.y > HEIGHT:
                balas.remove(bala)
                continue

            # Colisao Bala -> Inimigo
            for z in inimigos:
                if bala.colliderect(z):
                    if bala in balas:
                        balas.remove(bala)

                    # Calculo de Dano Personalizado
                    dano_aplicado = 0
                    # HP Base Definido na criacao: Zumbi=4, Robo=8 (Dano Base Padrao = 2)
                    
                    if nivel_tiro == 0: # Nivel 1 (Usuario chama de Nivel 1)
                        dano_aplicado = 2 # Zumbi(4->2 hits), Robo(8->4 hits)
                    elif nivel_tiro == 1: # Nivel 2
                        if z.tipo == "zombie": dano_aplicado = 4 # Zumbi(4->1 hit)
                        elif z.tipo == "robot": dano_aplicado = 2.7 # Robo(8->~3 hits: 8/2.7=2.96)
                    elif nivel_tiro >= 2: # Nivel 3
                        dano_aplicado = 4 # Zumbi(4->1 hit), Robo(8->2 hits)

                    z.hp -= dano_aplicado
                    if z.hp <= 0:
                        if z in inimigos:
                            inimigos.remove(z)
                        if z.tipo == "robot":
                            pontos += 50
                        else:
                            pontos += 10 + int(z.velocidade * 10)
                        sounds.explosion.play()
                    else:
                        sounds.block_hit.play()

                    break

            # Colisao Bala -> Bloco
            for b in blocos:
                if bala.colliderect(b):
                    if bala in balas:
                        balas.remove(bala)
                    
                    # Calculo de Dano Caixa (HP Base=20)
                    dano_caixa = 0
                    if nivel_tiro == 0: # Nivel 1
                        dano_caixa = 2 # 20 / 2 = 10 hits
                    elif nivel_tiro == 1: # Nivel 2
                        dano_caixa = 2.9 # 20 / 2.9 = 6.89 (~7 hits)
                    elif nivel_tiro == 2: # Nivel 3
                        dano_caixa = 4 # 20 / 4 = 5 hits
                    elif nivel_tiro >= 3: # Nivel 4 (Novo)
                        dano_caixa = 5 # 20 / 5 = 4 hits

                    b.hp -= dano_caixa
                    
                    # Efeito visual de apagar
                    if hasattr(b, 'hp_max') and b.hp_max > 0:
                        nova_opacidade = b.hp / b.hp_max
                        b.opacity = max(0, min(1, nova_opacidade))
                    elif not hasattr(b, 'hp_max'):
                         # Fallback para caixas antigas se houver
                         b.opacity = 0.5

                    if b.hp <= 0:
                        if b in blocos:
                            blocos.remove(b)
                        pontos += 1
                        sounds.explosion.play()
                    else:
                        sounds.block_hit.play()
                    break


# Inicia o processo
iniciar_intro()

pgzrun.go()