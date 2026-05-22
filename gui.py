import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame

from jogo_da_velha import criar_board, faz_movimento, get_input_valido, \
    print_board, verifica_ganhador, verica_movimento

from minimax import movimento_ia, movimento_ia_facil, movimento_ia_medio

pygame.mixer.init()
pygame.mixer.music.load('musica.mp3')
pygame.mixer.music.play()

pygame.font.init()

# Tarefa 4 (Customização): cor de fundo personalizada — laranja escuro
COR_FUNDO    = (200, 80, 20)
COR_LINHA    = (255, 255, 255)
COR_DESTAQUE = (255, 230, 50)
COR_TEXTO    = (255, 255, 255)

TAMANHO = 200  # tamanho de cada célula (600 / 3)


def draw_board(win, board):
    # Grade
    for k in range(1, 3):
        pygame.draw.line(win, COR_LINHA, (0, k * TAMANHO), (600, k * TAMANHO), 4)
        pygame.draw.line(win, COR_LINHA, (k * TAMANHO, 0), (k * TAMANHO, 600), 4)

    font = pygame.font.SysFont('comicsans', 120, bold=True)

    # Tarefa 1: percorre as 9 células corretamente (i = linha, j = coluna)
    for i in range(3):
        for j in range(3):
            simbolo = board[i][j].strip()
            if simbolo:
                cor = (255, 80, 80) if simbolo == 'X' else (80, 220, 120)
                text = font.render(simbolo, True, cor)
                cx = j * TAMANHO + TAMANHO // 2
                cy = i * TAMANHO + TAMANHO // 2
                win.blit(text, (cx - text.get_width() // 2,
                                cy - text.get_height() // 2))


def draw_hud(win, dificuldade, jogador):
    """Tarefa 4 (Feedback Visual): exibe dificuldade e vez na parte superior."""
    font = pygame.font.SysFont('comicsans', 24, bold=True)
    nomes = {1: 'FACIL', 2: 'MEDIO', 3: 'DIFICIL'}
    vez = 'Voce (X)' if jogador == 0 else 'IA (O)'
    label = f"Dificuldade: {nomes[dificuldade]}   |   Vez: {vez}"
    surf = font.render(label, True, COR_DESTAQUE)
    # fundo semitransparente atrás do texto
    bg = pygame.Surface((surf.get_width() + 16, surf.get_height() + 6))
    bg.set_alpha(120)
    bg.fill((0, 0, 0))
    win.blit(bg, (6, 6))
    win.blit(surf, (14, 8))


def redraw_window(win, board, dificuldade=None, jogador=0):
    win.fill(COR_FUNDO)
    if dificuldade:
        draw_hud(win, dificuldade, jogador)
    draw_board(win, board)


# ── Tela de seleção de dificuldade ──────────────────────────────────────────
def tela_selecao(win):
    """Aguarda o jogador pressionar 1, 2 ou 3 e retorna o nível escolhido."""
    font_titulo = pygame.font.SysFont('comicsans', 52, bold=True)
    font_opcao  = pygame.font.SysFont('comicsans', 38, bold=True)
    font_dica   = pygame.font.SysFont('comicsans', 22)

    opcoes = [
        ('1  -  Facil',   (80, 220, 120)),
        ('2  -  Medio',   (255, 210,  50)),
        ('3  -  Dificil', (255,  80,  80)),
    ]

    while True:
        win.fill(COR_FUNDO)

        titulo = font_titulo.render('JOGO DA VELHA', True, COR_DESTAQUE)
        win.blit(titulo, (300 - titulo.get_width() // 2, 70))

        sub = font_opcao.render('Escolha a dificuldade:', True, COR_TEXTO)
        win.blit(sub, (300 - sub.get_width() // 2, 175))

        for idx, (texto, cor) in enumerate(opcoes):
            surf = font_opcao.render(texto, True, cor)
            win.blit(surf, (300 - surf.get_width() // 2, 255 + idx * 75))

        dica = font_dica.render('Pressione 1, 2 ou 3 no teclado', True, (220, 200, 180))
        win.blit(dica, (300 - dica.get_width() // 2, 510))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    return 1
                elif event.key == pygame.K_2:
                    return 2
                elif event.key == pygame.K_3:
                    return 3


# ── Tela de resultado ────────────────────────────────────────────────────────
def tela_resultado(win, ganhador):
    font     = pygame.font.SysFont('comicsans', 58, bold=True)
    font_sub = pygame.font.SysFont('comicsans', 26)

    if ganhador == 'EMPATE':
        msg, cor = 'EMPATE!', (255, 220, 50)
    elif ganhador == 'X':
        msg, cor = 'VOCE VENCEU!', (80, 220, 120)
    else:
        msg, cor = 'IA VENCEU!', (255, 80, 80)

    overlay = pygame.Surface((600, 600), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    win.blit(overlay, (0, 0))

    surf = font.render(msg, True, cor)
    win.blit(surf, (300 - surf.get_width() // 2, 220))

    sub = font_sub.render('R = jogar novamente   |   Q = sair', True, (220, 220, 220))
    win.blit(sub, (300 - sub.get_width() // 2, 320))

    pygame.display.update()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return True
                elif event.key == pygame.K_q:
                    return False


# ── Loop principal ───────────────────────────────────────────────────────────
def main():
    win = pygame.display.set_mode((600, 600))
    pygame.display.set_caption('Jogo da Velha')

    jogar_novamente = True

    while jogar_novamente:
        # Tarefa 4: captura de teclado para escolha de dificuldade antes do jogo
        dificuldade = tela_selecao(win)
        if dificuldade is None:
            break

        board   = criar_board()
        jogador = 0
        ganhador = verifica_ganhador(board)

        redraw_window(win, board, dificuldade, jogador)
        pygame.display.update()

        while not ganhador:
            print_board(board)

            if jogador == 0:
                # ── Turno do humano ──────────────────────────────────
                jogou = False
                while not jogou:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                            return
                        elif event.type == pygame.MOUSEBUTTONUP:
                            pos = pygame.mouse.get_pos()
                            # Tarefa 1: mapeamento correto clique → célula
                            i = int(pos[1] / TAMANHO)  # Y → linha
                            j = int(pos[0] / TAMANHO)  # X → coluna
                            if verica_movimento(board, i, j):
                                faz_movimento(board, i, j, jogador)
                                jogador = (jogador + 1) % 2
                                jogou = True

            else:
                # ── Turno da IA (Tarefa 4: condicional de dificuldade) ──
                pygame.time.delay(400)

                if dificuldade == 1:
                    movimento_ia_facil(board, jogador)
                elif dificuldade == 2:
                    movimento_ia_medio(board, jogador)
                else:  # dificuldade == 3 — Minimax (invencível)
                    i, j = movimento_ia(board, jogador)
                    faz_movimento(board, i, j, jogador)

                jogador = (jogador + 1) % 2

            ganhador = verifica_ganhador(board)
            redraw_window(win, board, dificuldade, jogador)
            pygame.display.update()

        jogar_novamente = tela_resultado(win, ganhador)


main()