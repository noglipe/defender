import pgzrun
import sys

# JANELA
WIDTH = 800
HEIGHT = 600
TITLE = "Defensor"

# ESTADO DO JOGO
estado = "INTRO"
indice_menu = 0
music_play = True

# Opções menu
opcoes_texto = ["INICIAR JOGO", "MÚSICA: ON", "SAIR"]

# --- CONFIGURAÇÕES DE ATORES ---
LOGO = Actor("logo_intro.png")
LOGO.pos = (WIDTH/2, HEIGHT/2)
LOGO.opacity = 0 

# --- LÓGICA DE ANIMAÇÃO ENCADEADA ---

def ir_para_menu():
    global estado
    estado = "MENU"
    sounds.music.play()

def iniciar_intro():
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
        screen.fill((0, 50, 0)) # Fundo verde provisório
        screen.draw.text("JOGO RODANDO...", center=(WIDTH/2, HEIGHT/2), fontsize=50)
        sounds.music.stop()


# Inicia o processo
iniciar_intro()

pgzrun.go()