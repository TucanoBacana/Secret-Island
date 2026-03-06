import pygame
import math
import random
import sys

pygame.init()
try:
    pygame.mixer.init()
    SOM_HABILITADO = True
except:
    SOM_HABILITADO = False

# =========================================================
# CONFIG
# =========================================================
LARGURA = 1200
ALTURA = 700
FPS = 60

tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.FULLSCREEN)
pygame.display.set_caption("Ilha FPS")
clock = pygame.time.Clock()

pygame.mouse.set_visible(True)
pygame.event.set_grab(False)

# =========================================================
# CORES
# =========================================================
PRETO = (0, 0, 0)
BRANCO = (255, 255, 255)
VERDE = (0, 255, 0)
VERDE_VIDA = (0, 220, 80)
VERMELHO = (220, 50, 50)
AMARELO = (255, 220, 0)
CINZA_ESCURO = (50, 50, 50)
AZUL_CEU = (90, 150, 210)
AZUL_AGUA = (20, 90, 150)
AREIA = (194, 178, 128)
PEDRA = (100, 85, 70)
ROXO = (160, 0, 220)
AZUL_AK = (70, 140, 255)

# =========================================================
# FONTES
# =========================================================
fonte = pygame.font.SysFont("Arial", 24)
fonte_pequena = pygame.font.SysFont("Arial", 18)
fonte_menu = pygame.font.SysFont("Arial", 38)
fonte_titulo = pygame.font.SysFont("Arial", 72)
fonte_g = pygame.font.SysFont("Arial", 60)

# =========================================================
# HELPERS
# =========================================================
def carregar_imagem(path, alpha=True):
    try:
        img = pygame.image.load(path)
        return img.convert_alpha() if alpha else img.convert()
    except:
        return None

def carregar_som(path):
    if not SOM_HABILITADO:
        return None
    try:
        return pygame.mixer.Sound(path)
    except:
        return None

def tocar(som):
    if SOM_HABILITADO and som:
        som.play()

def tocar_musica():
    if SOM_HABILITADO and musica_carregada:
        if not pygame.mixer.music.get_busy():
            pygame.mixer.music.play(-1)

def parar_musica():
    if SOM_HABILITADO and musica_carregada:
        pygame.mixer.music.stop()

# =========================================================
# MAPA
# =========================================================
mapa = [
    "11111111111111111111",
    "11111111111111111111",
    "11111100000000111111",
    "11110000000000001111",
    "11100000011100000111",
    "11000000011110000011",
    "11000000000000000011",
    "11000111100011100011",
    "11000000000011100011",
    "11100000000000000111",
    "11110000011100001111",
    "11111000000000011111",
    "11111110000001111111",
    "11111111111111111111",
]

TAMANHO_BLOCO = 64
MAPA_LARGURA = len(mapa[0])
MAPA_ALTURA = len(mapa)

# =========================================================
# PLAYER
# =========================================================
jogador_x = 6.5 * TAMANHO_BLOCO
jogador_y = 6.5 * TAMANHO_BLOCO
angulo = 0
velocidade = 4.8
sens_mouse = 0.0038
raio_jogador = 14

vida = 100
score = 0

# =========================================================
# ARMAS
# =========================================================
armas = {
    "pistola": {
        "nome": "Pistola",
        "pente_max": 12,
        "pente": 12,
        "reserva": 72,
        "dano": 18,
        "vel_projetil": 12,
        "cooldown_tiro": 18,
        "auto": False,
        "tempo_recarga": 42,
    },
    "ak47": {
        "nome": "AK-47",
        "pente_max": 35,
        "pente": 35,
        "reserva": 140,
        "dano": 30,
        "vel_projetil": 15,
        "cooldown_tiro": 6,
        "auto": True,
        "tempo_recarga": 55,
    }
}

arma_atual = "pistola"
ak_desbloqueada = False
cooldown_arma = 0
recarregando = False
tempo_recarga = 0
anim_arma = 0
mouse_segurar = False

AK_POS = (10.0 * TAMANHO_BLOCO, 7.0 * TAMANHO_BLOCO)

MEDKITS_POSICOES_FIXAS = [
    (4.0 * TAMANHO_BLOCO, 4.0 * TAMANHO_BLOCO),
    (14.0 * TAMANHO_BLOCO, 4.5 * TAMANHO_BLOCO),
    (6.0 * TAMANHO_BLOCO, 10.5 * TAMANHO_BLOCO),
]
medkits = []

# =========================================================
# RAYCAST
# =========================================================
FOV = math.pi / 3
NUM_RAIOS = 320
DELTA_ANGULO = FOV / NUM_RAIOS
PROF_MAX = 900
DIST_PROJ = (LARGURA / 2) / math.tan(FOV / 2)
ESCALA = LARGURA / NUM_RAIOS
zbuffer = [PROF_MAX] * NUM_RAIOS

# =========================================================
# IMAGENS
# =========================================================
menu_bg = carregar_imagem("menu_bg.png", alpha=False)
if menu_bg:
    menu_bg = pygame.transform.scale(menu_bg, (LARGURA, ALTURA))

pistola_img = carregar_imagem("pistola.png")
ak47_img = carregar_imagem("ak47.png")
enemy_img = carregar_imagem("enemy.png")
boss_img = carregar_imagem("boss.png")

# =========================================================
# SONS / MÚSICA
# =========================================================
som_pistola = carregar_som("pistol.mp3")
som_ak47 = carregar_som("ak47.mp3")
som_reload = carregar_som("reload.mp3")
som_pickup = carregar_som("pickup.mp3")

musica_carregada = False
if SOM_HABILITADO:
    try:
        pygame.mixer.music.load("musica_fundo.mp3")
        pygame.mixer.music.set_volume(0.50)
        musica_carregada = True
    except:
        musica_carregada = False

# =========================================================
# ESTADO
# =========================================================
onda_atual = 1
MAX_ONDAS = 5
inimigos = []
projeteis = []
estado_jogo = "menu"

pontos_spawn = [
    (3.5, 3.5),
    (15.5, 3.5),
    (16.0, 9.5),
    (5.0, 11.0),
    (10.0, 3.0),
    (13.0, 11.0),
    (8.0, 10.5),
    (14.0, 6.0),
]

botao_jogar = pygame.Rect(LARGURA // 2 - 160, ALTURA // 2 - 20, 320, 70)
botao_sair = pygame.Rect(LARGURA // 2 - 160, ALTURA // 2 + 70, 320, 70)

# =========================================================
# UTIL
# =========================================================
def dentro_mapa(mx, my):
    return 0 <= mx < MAPA_LARGURA and 0 <= my < MAPA_ALTURA

def colisao_parede(x, y):
    mx = int(x // TAMANHO_BLOCO)
    my = int(y // TAMANHO_BLOCO)
    if not dentro_mapa(mx, my):
        return True
    return mapa[my][mx] == "1"

def colisao_circulo_parede(x, y, raio):
    pontos = [
        (x - raio, y), (x + raio, y),
        (x, y - raio), (x, y + raio),
        (x - raio * 0.7, y - raio * 0.7),
        (x + raio * 0.7, y - raio * 0.7),
        (x - raio * 0.7, y + raio * 0.7),
        (x + raio * 0.7, y + raio * 0.7),
    ]
    return any(colisao_parede(px, py) for px, py in pontos)

def mover_com_colisao(x, y, dx, dy, raio):
    nx = x + dx
    ny = y + dy

    min_x = TAMANHO_BLOCO + raio
    min_y = TAMANHO_BLOCO + raio
    max_x = (MAPA_LARGURA - 1) * TAMANHO_BLOCO - raio
    max_y = (MAPA_ALTURA - 1) * TAMANHO_BLOCO - raio

    nx = max(min_x, min(nx, max_x))
    ny = max(min_y, min(ny, max_y))

    if not colisao_circulo_parede(nx, y, raio):
        x = nx
    if not colisao_circulo_parede(x, ny, raio):
        y = ny

    return x, y

def normalizar_angulo(a):
    while a < -math.pi:
        a += 2 * math.pi
    while a > math.pi:
        a -= 2 * math.pi
    return a

def linha_de_visao(x1, y1, x2, y2, passo=8):
    dx = x2 - x1
    dy = y2 - y1
    dist = math.hypot(dx, dy)
    if dist == 0:
        return True

    passos = int(dist / passo)
    for i in range(passos):
        t = i / max(1, passos)
        x = x1 + dx * t
        y = y1 + dy * t
        if colisao_parede(x, y):
            return False
    return True

def posicao_valida_spawn(px, py, raio=16):
    x = px * TAMANHO_BLOCO
    y = py * TAMANHO_BLOCO
    if colisao_circulo_parede(x, y, raio):
        return False
    if math.hypot(jogador_x - x, jogador_y - y) < 140:
        return False
    return True

# =========================================================
# MEDKITS
# =========================================================
def resetar_medkits():
    global medkits
    medkits = []
    for x, y in MEDKITS_POSICOES_FIXAS:
        medkits.append({
            "x": x,
            "y": y,
            "ativo": True,
            "cura": 25
        })

def atualizar_medkits():
    global vida
    for kit in medkits:
        if not kit["ativo"]:
            continue
        dist = math.hypot(jogador_x - kit["x"], jogador_y - kit["y"])
        if dist < 28 and vida < 100:
            vida = min(100, vida + kit["cura"])
            kit["ativo"] = False

# =========================================================
# ARMAS
# =========================================================
def arma_info():
    return armas[arma_atual]

def trocar_para_pistola():
    global arma_atual
    arma_atual = "pistola"

def trocar_para_ak():
    global arma_atual
    if ak_desbloqueada:
        arma_atual = "ak47"

def recarregar():
    global recarregando, tempo_recarga
    arma = arma_info()

    if recarregando or arma["pente"] >= arma["pente_max"] or arma["reserva"] <= 0:
        return

    recarregando = True
    tempo_recarga = arma["tempo_recarga"]
    tocar(som_reload)

def atualizar_recarga():
    global recarregando, tempo_recarga

    if not recarregando:
        return

    tempo_recarga -= 1
    if tempo_recarga <= 0:
        arma = arma_info()
        falta = arma["pente_max"] - arma["pente"]
        colocar = min(falta, arma["reserva"])
        arma["pente"] += colocar
        arma["reserva"] -= colocar
        recarregando = False

def tentar_pegar_ak():
    global ak_desbloqueada, arma_atual
    if ak_desbloqueada:
        return

    dist = math.hypot(jogador_x - AK_POS[0], jogador_y - AK_POS[1])
    if dist < 35:
        ak_desbloqueada = True
        arma_atual = "ak47"
        tocar(som_pickup)

def atirar():
    global cooldown_arma, anim_arma

    if recarregando:
        return

    arma = arma_info()
    if cooldown_arma > 0 or arma["pente"] <= 0:
        return

    projeteis.append({
        "x": jogador_x,
        "y": jogador_y,
        "angulo": angulo,
        "vel": arma["vel_projetil"],
        "vida": 70,
        "arma": arma_atual,
        "dano": arma["dano"]
    })

    arma["pente"] -= 1
    cooldown_arma = arma["cooldown_tiro"]
    anim_arma = 8

    if arma_atual == "pistola":
        tocar(som_pistola)
    else:
        tocar(som_ak47)

# =========================================================
# INIMIGOS
# =========================================================
def criar_inimigo(px, py, tipo="comum"):
    mult_vida = 1 + (onda_atual - 1) * 0.35

    if tipo == "comum":
        vida_base = 95
        return {
            "x": px * TAMANHO_BLOCO,
            "y": py * TAMANHO_BLOCO,
            "vida": int(vida_base * mult_vida),
            "vida_max": int(vida_base * mult_vida),
            "vel": 4.0 + (onda_atual - 1) * 0.12,
            "raio": 16,
            "cooldown": 0,
            "boss": False,
            "tipo": "comum",
            "dano": 7
        }
    elif tipo == "especial":
        vida_base = 180
        return {
            "x": px * TAMANHO_BLOCO,
            "y": py * TAMANHO_BLOCO,
            "vida": int(vida_base * mult_vida),
            "vida_max": int(vida_base * mult_vida),
            "vel": 2.8 + (onda_atual - 1) * 0.08,
            "raio": 20,
            "cooldown": 0,
            "boss": False,
            "tipo": "especial",
            "dano": 14
        }
    else:
        vida_base = 360
        return {
            "x": px * TAMANHO_BLOCO,
            "y": py * TAMANHO_BLOCO,
            "vida": int(vida_base * mult_vida),
            "vida_max": int(vida_base * mult_vida),
            "vel": 2.2,
            "raio": 28,
            "cooldown": 0,
            "boss": True,
            "tipo": "boss",
            "dano": 22
        }

def iniciar_onda(n):
    inimigos.clear()

    qtd_comuns = min(3 + n, 7)
    qtd_especiais = 1 if n >= 2 else 0
    if n >= 4:
        qtd_especiais = 2

    spawns_validos = [p for p in pontos_spawn if posicao_valida_spawn(p[0], p[1], 18)]
    random.shuffle(spawns_validos)

    idx = 0
    for _ in range(qtd_comuns):
        if idx >= len(spawns_validos):
            break
        px, py = spawns_validos[idx]
        inimigos.append(criar_inimigo(px, py, "comum"))
        idx += 1

    for _ in range(qtd_especiais):
        if idx >= len(spawns_validos):
            break
        px, py = spawns_validos[idx]
        inimigos.append(criar_inimigo(px, py, "especial"))
        idx += 1

    if n == 5:
        px, py = 10.0, 7.0
        if posicao_valida_spawn(px, py, 28):
            inimigos.append(criar_inimigo(px, py, "boss"))

def proxima_onda():
    global onda_atual, estado_jogo
    if not inimigos and onda_atual < MAX_ONDAS:
        onda_atual += 1
        iniciar_onda(onda_atual)
    elif not inimigos and onda_atual == MAX_ONDAS:
        estado_jogo = "vitoria"

def atualizar_inimigos():
    global vida, estado_jogo

    for inimigo in inimigos[:]:
        dx = jogador_x - inimigo["x"]
        dy = jogador_y - inimigo["y"]
        dist = math.hypot(dx, dy)

        if dist <= 0:
            continue

        if inimigo["cooldown"] > 0:
            inimigo["cooldown"] -= 1

        perseguir = linha_de_visao(inimigo["x"], inimigo["y"], jogador_x, jogador_y) or dist < 260

        if perseguir and dist > 32:
            vx = (dx / dist) * inimigo["vel"]
            vy = (dy / dist) * inimigo["vel"]

            novo_x, novo_y = mover_com_colisao(
                inimigo["x"], inimigo["y"], vx, vy, inimigo["raio"]
            )

            if not colisao_circulo_parede(novo_x, novo_y, inimigo["raio"]):
                inimigo["x"] = novo_x
                inimigo["y"] = novo_y

        if dist < (34 + inimigo["raio"] * 0.3) and inimigo["cooldown"] <= 0:
            vida -= inimigo["dano"]
            inimigo["cooldown"] = 26 if inimigo["tipo"] == "comum" else 34

    if vida <= 0:
        estado_jogo = "gameover"

# =========================================================
# PROJÉTEIS
# =========================================================
def atualizar_projeteis():
    global score

    for p in projeteis[:]:
        p["x"] += math.cos(p["angulo"]) * p["vel"]
        p["y"] += math.sin(p["angulo"]) * p["vel"]
        p["vida"] -= 1

        if p["vida"] <= 0 or colisao_parede(p["x"], p["y"]):
            if p in projeteis:
                projeteis.remove(p)
            continue

        for inimigo in inimigos[:]:
            dx = inimigo["x"] - p["x"]
            dy = inimigo["y"] - p["y"]

            if math.hypot(dx, dy) < inimigo["raio"] + 6:
                inimigo["vida"] -= p["dano"]

                if p in projeteis:
                    projeteis.remove(p)

                if inimigo["vida"] <= 0:
                    if inimigo in inimigos:
                        inimigos.remove(inimigo)
                        score += 300 if inimigo["boss"] else 100
                break

# =========================================================
# DESENHO 3D
# =========================================================
def desenhar_mundo():
    pygame.draw.rect(tela, AZUL_CEU, (0, 0, LARGURA, ALTURA // 2))
    pygame.draw.rect(tela, AREIA, (0, ALTURA // 2, LARGURA, ALTURA // 2))

    ang_inicial = angulo - FOV / 2

    for r in range(NUM_RAIOS):
        ang = ang_inicial + r * DELTA_ANGULO
        zbuffer[r] = PROF_MAX

        for prof in range(1, PROF_MAX):
            x = jogador_x + prof * math.cos(ang)
            y = jogador_y + prof * math.sin(ang)

            mx = int(x // TAMANHO_BLOCO)
            my = int(y // TAMANHO_BLOCO)

            if not dentro_mapa(mx, my):
                break

            if mapa[my][mx] == "1":
                prof_corr = prof * math.cos(angulo - ang)
                prof_corr = max(1, prof_corr)
                zbuffer[r] = prof_corr

                altura = (TAMANHO_BLOCO / prof_corr) * DIST_PROJ
                brilho = max(40, 255 - int(prof_corr * 0.32))
                cor = (brilho, int(brilho * 0.8), int(brilho * 0.55))

                pygame.draw.rect(
                    tela,
                    cor,
                    (r * ESCALA, ALTURA / 2 - altura / 2, ESCALA + 1, altura)
                )
                break

def desenhar_ak_no_chao():
    if ak_desbloqueada:
        return

    dx = AK_POS[0] - jogador_x
    dy = AK_POS[1] - jogador_y
    dist = math.hypot(dx, dy)
    ang_item = normalizar_angulo(math.atan2(dy, dx) - angulo)

    if -FOV / 2 < ang_item < FOV / 2 and dist > 5:
        dist_corr = dist * math.cos(ang_item)
        if dist_corr <= 0:
            return

        tamanho = max(18, min(180, int(5000 / (dist_corr + 1))))
        tela_x = (ang_item + FOV / 2) / FOV * LARGURA
        coluna = int(tela_x / ESCALA)

        if 0 <= coluna < NUM_RAIOS and dist_corr < zbuffer[coluna]:
            if ak47_img:
                item = pygame.transform.scale(ak47_img, (tamanho, max(20, tamanho // 2)))
                tela.blit(item, (tela_x - tamanho // 2, ALTURA // 2 + 70))
            else:
                pygame.draw.rect(tela, AZUL_AK, (tela_x - tamanho // 2, ALTURA // 2 + 60, tamanho, tamanho // 3))

def desenhar_medkits_3d():
    for kit in medkits:
        if not kit["ativo"]:
            continue

        dx = kit["x"] - jogador_x
        dy = kit["y"] - jogador_y
        dist = math.hypot(dx, dy)
        ang_item = normalizar_angulo(math.atan2(dy, dx) - angulo)

        if -FOV / 2 < ang_item < FOV / 2 and dist > 5:
            dist_corr = dist * math.cos(ang_item)
            if dist_corr <= 0:
                continue

            tamanho = max(16, min(120, int(3500 / (dist_corr + 1))))
            tela_x = (ang_item + FOV / 2) / FOV * LARGURA
            coluna = int(tela_x / ESCALA)

            if 0 <= coluna < NUM_RAIOS and dist_corr < zbuffer[coluna]:
                base_y = int(ALTURA / 2 + 50)
                pygame.draw.rect(
                    tela,
                    BRANCO,
                    (int(tela_x - tamanho / 2), base_y, tamanho, tamanho),
                    border_radius=6
                )

                cruz_w = max(4, tamanho // 4)
                cruz_h = max(10, tamanho // 2)

                pygame.draw.rect(
                    tela,
                    VERDE_VIDA,
                    (int(tela_x - cruz_w // 2), int(base_y + tamanho // 2 - cruz_h // 2), cruz_w, cruz_h)
                )
                pygame.draw.rect(
                    tela,
                    VERDE_VIDA,
                    (int(tela_x - cruz_h // 2), int(base_y + tamanho // 2 - cruz_w // 2), cruz_h, cruz_w)
                )

def desenhar_inimigos():
    sprites = []

    for inimigo in inimigos:
        dx = inimigo["x"] - jogador_x
        dy = inimigo["y"] - jogador_y
        dist = math.hypot(dx, dy)

        if dist < 5:
            continue

        ang_i = math.atan2(dy, dx) - angulo
        ang_i = normalizar_angulo(ang_i)

        if -FOV / 2 - 0.2 < ang_i < FOV / 2 + 0.2:
            sprites.append((dist, ang_i, inimigo))

    sprites.sort(reverse=True, key=lambda s: s[0])

    for dist, ang_i, inimigo in sprites:
        dist_corr = dist * math.cos(ang_i)
        if dist_corr <= 0:
            continue

        tamanho = (TAMANHO_BLOCO / max(dist_corr, 0.0001)) * DIST_PROJ
        tamanho = max(28, min(420, tamanho * (1.35 if inimigo["boss"] else 1)))

        tela_x = (ang_i + FOV / 2) / FOV * LARGURA
        tela_y = ALTURA / 2 - tamanho / 2
        coluna = int(tela_x / ESCALA)

        if 0 <= coluna < NUM_RAIOS and dist_corr < zbuffer[coluna] + 20:
            img = boss_img if inimigo["boss"] else enemy_img

            if img:
                sprite = pygame.transform.scale(img, (int(tamanho), int(tamanho)))
                tela.blit(sprite, (tela_x - tamanho / 2, tela_y))
            else:
                if inimigo["tipo"] == "comum":
                    cor = (180, 40, 40)
                elif inimigo["tipo"] == "especial":
                    cor = ROXO
                else:
                    cor = (255, 120, 0)

                pygame.draw.rect(tela, cor, (tela_x - tamanho / 2, tela_y, tamanho, tamanho))

            barra_larg = int(tamanho)
            barra_x = int(tela_x - tamanho / 2)
            barra_y = int(tela_y - 12)
            pygame.draw.rect(tela, CINZA_ESCURO, (barra_x, barra_y, barra_larg, 6))
            pygame.draw.rect(
                tela,
                VERDE,
                (barra_x, barra_y, int(barra_larg * (inimigo["vida"] / inimigo["vida_max"])), 6)
            )

def desenhar_projeteis_3d():
    for p in projeteis:
        dx = p["x"] - jogador_x
        dy = p["y"] - jogador_y
        dist = math.hypot(dx, dy)
        ang_p = normalizar_angulo(math.atan2(dy, dx) - angulo)

        if -FOV / 2 < ang_p < FOV / 2 and dist > 2:
            dist_corr = dist * math.cos(ang_p)
            tamanho = max(3, min(16, int(2400 / (dist_corr + 1))))
            tela_x = (ang_p + FOV / 2) / FOV * LARGURA
            coluna = int(tela_x / ESCALA)

            if 0 <= coluna < NUM_RAIOS and dist_corr < zbuffer[coluna]:
                cor = AMARELO if p["arma"] == "pistola" else AZUL_AK
                pygame.draw.circle(tela, cor, (int(tela_x), ALTURA // 2), tamanho)

# =========================================================
# MINIMAPA
# =========================================================
def desenhar_minimapa():
    escala = 10
    ox, oy = 20, 20

    pygame.draw.rect(tela, (20, 20, 20), (ox - 4, oy - 4, MAPA_LARGURA * escala + 8, MAPA_ALTURA * escala + 8))

    for y, linha in enumerate(mapa):
        for x, c in enumerate(linha):
            cor = PEDRA if c == "1" else AZUL_AGUA
            pygame.draw.rect(tela, cor, (ox + x * escala, oy + y * escala, escala - 1, escala - 1))

    if not ak_desbloqueada:
        akx = ox + int((AK_POS[0] / TAMANHO_BLOCO) * escala)
        aky = oy + int((AK_POS[1] / TAMANHO_BLOCO) * escala)
        pygame.draw.circle(tela, AZUL_AK, (akx, aky), 4)

    for kit in medkits:
        if not kit["ativo"]:
            continue
        kx = ox + int((kit["x"] / TAMANHO_BLOCO) * escala)
        ky = oy + int((kit["y"] / TAMANHO_BLOCO) * escala)
        pygame.draw.circle(tela, VERDE_VIDA, (kx, ky), 4)

    for inimigo in inimigos:
        ix = ox + int((inimigo["x"] / TAMANHO_BLOCO) * escala)
        iy = oy + int((inimigo["y"] / TAMANHO_BLOCO) * escala)

        if inimigo["tipo"] == "comum":
            cor = VERMELHO
        elif inimigo["tipo"] == "especial":
            cor = ROXO
        else:
            cor = AMARELO

        pygame.draw.circle(tela, cor, (ix, iy), 4)

    for p in projeteis:
        px = ox + int((p["x"] / TAMANHO_BLOCO) * escala)
        py = oy + int((p["y"] / TAMANHO_BLOCO) * escala)
        pygame.draw.circle(tela, AMARELO, (px, py), 2)

    px = ox + int((jogador_x / TAMANHO_BLOCO) * escala)
    py = oy + int((jogador_y / TAMANHO_BLOCO) * escala)
    pygame.draw.circle(tela, VERDE, (px, py), 5)

    dx = math.cos(angulo) * 16
    dy = math.sin(angulo) * 16
    pygame.draw.line(tela, BRANCO, (px, py), (px + dx, py + dy), 2)

# =========================================================
# HUD / ARMA / MIRA
# =========================================================
def desenhar_hud():
    arma = arma_info()
    texto_arma = arma["nome"]
    if recarregando:
        texto_arma += " (RECARREGANDO)"

    tela.blit(fonte.render(f"Vida: {max(0, int(vida))}", True, BRANCO), (20, ALTURA - 120))
    tela.blit(fonte.render(f"Arma: {texto_arma}", True, BRANCO), (20, ALTURA - 90))
    tela.blit(fonte.render(f"Munição: {arma['pente']}/{arma['reserva']}", True, BRANCO), (20, ALTURA - 60))
    tela.blit(fonte.render(f"Score: {score}", True, BRANCO), (20, ALTURA - 30))
    tela.blit(fonte.render(f"Onda: {onda_atual}/{MAX_ONDAS}", True, BRANCO), (280, ALTURA - 90))
    tela.blit(fonte.render(f"Inimigos: {len(inimigos)}", True, BRANCO), (280, ALTURA - 60))

    if not ak_desbloqueada:
        tela.blit(fonte_pequena.render("AK-47 no centro do mapa", True, AZUL_AK), (20, ALTURA - 145))

def desenhar_mira():
    cx, cy = LARGURA // 2, ALTURA // 2
    pygame.draw.line(tela, BRANCO, (cx - 8, cy), (cx + 8, cy), 2)
    pygame.draw.line(tela, BRANCO, (cx, cy - 8), (cx, cy + 8), 2)

def desenhar_arma():
    global anim_arma

    offset_y = 0
    if anim_arma > 0:
        offset_y = int((8 - anim_arma) * 1.5)
        anim_arma -= 1

    if arma_atual == "pistola":
        if pistola_img:
            img = pygame.transform.scale(pistola_img, (300, 300))
            tela.blit(img, (LARGURA // 2 - 90, ALTURA - 250 + offset_y))
        else:
            pygame.draw.rect(tela, (85, 85, 85), (LARGURA // 2 - 28, ALTURA - 125 + offset_y, 56, 95), border_radius=8)
            pygame.draw.rect(tela, (130, 130, 130), (LARGURA // 2 - 8, ALTURA - 180 + offset_y, 16, 58), border_radius=6)
    else:
        if ak47_img:
            img = pygame.transform.scale(ak47_img, (460, 280))
            tela.blit(img, (LARGURA // 2 - 150, ALTURA - 230 + offset_y))
        else:
            pygame.draw.rect(tela, (60, 60, 60), (LARGURA // 2 - 80, ALTURA - 110 + offset_y, 160, 70), border_radius=10)
            pygame.draw.rect(tela, (100, 100, 100), (LARGURA // 2 - 18, ALTURA - 185 + offset_y, 36, 90), border_radius=8)
            pygame.draw.rect(tela, AZUL_AK, (LARGURA // 2 + 18, ALTURA - 170 + offset_y, 90, 12), border_radius=4)

# =========================================================
# MENU / FINAIS
# =========================================================
def desenhar_menu():
    if menu_bg:
        tela.blit(menu_bg, (0, 0))
    else:
        tela.fill((25, 25, 35))

    overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    tela.blit(overlay, (0, 0))

    titulo = fonte_titulo.render("ILHA SECRETA", True, BRANCO)
    subtitulo = fonte.render("Mouse look • pistola • AK-47 • 5 ondas • música", True, BRANCO)

    tela.blit(titulo, (LARGURA // 2 - titulo.get_width() // 2, 120))
    tela.blit(subtitulo, (LARGURA // 2 - subtitulo.get_width() // 2, 205))

    pygame.draw.rect(tela, (40, 120, 40), botao_jogar, border_radius=12)
    pygame.draw.rect(tela, (120, 40, 40), botao_sair, border_radius=12)

    txt_jogar = fonte_menu.render("Começar Jogo", True, BRANCO)
    txt_sair = fonte_menu.render("Sair", True, BRANCO)

    tela.blit(txt_jogar, (botao_jogar.centerx - txt_jogar.get_width() // 2, botao_jogar.centery - txt_jogar.get_height() // 2))
    tela.blit(txt_sair, (botao_sair.centerx - txt_sair.get_width() // 2, botao_sair.centery - txt_sair.get_height() // 2))

    info1 = fonte_pequena.render("W/S andar | A/D strafe | Mouse mira | Mouse esquerdo atira", True, BRANCO)
    info2 = fonte_pequena.render("1 pistola | 2 AK | R recarrega | ESC menu", True, BRANCO)

    tela.blit(info1, (LARGURA // 2 - info1.get_width() // 2, ALTURA - 90))
    tela.blit(info2, (LARGURA // 2 - info2.get_width() // 2, ALTURA - 60))

def desenhar_game_over():
    overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    tela.blit(overlay, (0, 0))

    txt = fonte_g.render("GAME OVER", True, VERMELHO)
    txt2 = fonte.render("Pressione R para jogar de novo", True, BRANCO)
    txt3 = fonte.render("Pressione ESC para voltar ao menu", True, BRANCO)

    tela.blit(txt, (LARGURA // 2 - txt.get_width() // 2, ALTURA // 2 - 60))
    tela.blit(txt2, (LARGURA // 2 - txt2.get_width() // 2, ALTURA // 2 + 20))
    tela.blit(txt3, (LARGURA // 2 - txt3.get_width() // 2, ALTURA // 2 + 60))

def desenhar_vitoria():
    overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    tela.blit(overlay, (0, 0))

    txt = fonte_g.render("VOCÊ SOBREVIVEU!", True, AMARELO)
    txt2 = fonte.render("As 5 ondas foram derrotadas", True, BRANCO)
    txt3 = fonte.render("Pressione R para jogar de novo", True, BRANCO)
    txt4 = fonte.render("Pressione ESC para voltar ao menu", True, BRANCO)

    tela.blit(txt, (LARGURA // 2 - txt.get_width() // 2, ALTURA // 2 - 70))
    tela.blit(txt2, (LARGURA // 2 - txt2.get_width() // 2, ALTURA // 2))
    tela.blit(txt3, (LARGURA // 2 - txt3.get_width() // 2, ALTURA // 2 + 40))
    tela.blit(txt4, (LARGURA // 2 - txt4.get_width() // 2, ALTURA // 2 + 75))

# =========================================================
# RESET
# =========================================================
def resetar_jogo():
    global jogador_x, jogador_y, angulo, vida, score, onda_atual, projeteis
    global estado_jogo, ak_desbloqueada, arma_atual, cooldown_arma, recarregando, tempo_recarga, anim_arma
    global mouse_segurar

    jogador_x = 6.5 * TAMANHO_BLOCO
    jogador_y = 6.5 * TAMANHO_BLOCO
    angulo = 0
    vida = 100
    score = 0
    onda_atual = 1
    projeteis = []

    armas["pistola"]["pente"] = 12
    armas["pistola"]["reserva"] = 72
    armas["ak47"]["pente"] = 35
    armas["ak47"]["reserva"] = 140

    ak_desbloqueada = False
    arma_atual = "pistola"
    cooldown_arma = 0
    recarregando = False
    tempo_recarga = 0
    anim_arma = 0
    mouse_segurar = False

    iniciar_onda(onda_atual)
    resetar_medkits()
    estado_jogo = "jogando"
    pygame.event.set_grab(True)
    pygame.mouse.set_visible(False)
    pygame.mouse.set_pos((LARGURA // 2, ALTURA // 2))
    tocar_musica()

# =========================================================
# LOOP
# =========================================================
rodando = True

while rodando:
    clock.tick(FPS)

    if cooldown_arma > 0:
        cooldown_arma -= 1

    if estado_jogo == "jogando":
        atualizar_recarga()
        tentar_pegar_ak()

        mx_mouse, _ = pygame.mouse.get_rel()
        angulo += mx_mouse * sens_mouse

        if mouse_segurar and arma_info()["auto"]:
            atirar()
    else:
        pygame.mouse.get_rel()

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            rodando = False

        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                if estado_jogo == "menu":
                    rodando = False
                else:
                    estado_jogo = "menu"
                    pygame.event.set_grab(False)
                    pygame.mouse.set_visible(True)
                    parar_musica()

            elif e.key == pygame.K_r:
                if estado_jogo in ["gameover", "vitoria"]:
                    resetar_jogo()
                elif estado_jogo == "jogando":
                    recarregar()

            elif e.key == pygame.K_1 and estado_jogo == "jogando":
                trocar_para_pistola()

            elif e.key == pygame.K_2 and estado_jogo == "jogando":
                trocar_para_ak()

        elif e.type == pygame.MOUSEBUTTONDOWN:
            if estado_jogo == "menu":
                if botao_jogar.collidepoint(e.pos):
                    pygame.mouse.set_visible(False)
                    resetar_jogo()
                elif botao_sair.collidepoint(e.pos):
                    rodando = False

            elif estado_jogo == "jogando":
                if e.button == 1:
                    mouse_segurar = True
                    atirar()

        elif e.type == pygame.MOUSEBUTTONUP:
            if estado_jogo == "jogando" and e.button == 1:
                mouse_segurar = False

    if estado_jogo == "jogando":
        teclas = pygame.key.get_pressed()

        mx = 0
        my = 0

        if teclas[pygame.K_w]:
            mx += math.cos(angulo) * velocidade
            my += math.sin(angulo) * velocidade
        if teclas[pygame.K_s]:
            mx -= math.cos(angulo) * velocidade
            my -= math.sin(angulo) * velocidade
        if teclas[pygame.K_a]:
            mx += math.cos(angulo - math.pi / 2) * velocidade
            my += math.sin(angulo - math.pi / 2) * velocidade
        if teclas[pygame.K_d]:
            mx += math.cos(angulo + math.pi / 2) * velocidade
            my += math.sin(angulo + math.pi / 2) * velocidade

        jogador_x, jogador_y = mover_com_colisao(jogador_x, jogador_y, mx, my, raio_jogador)

        atualizar_inimigos()
        atualizar_projeteis()
        atualizar_medkits()
        proxima_onda()

        tela.fill(PRETO)
        desenhar_mundo()
        desenhar_ak_no_chao()
        desenhar_medkits_3d()
        desenhar_inimigos()
        desenhar_projeteis_3d()
        desenhar_minimapa()
        desenhar_arma()
        desenhar_mira()
        desenhar_hud()

    elif estado_jogo == "gameover":
        tela.fill(PRETO)
        desenhar_mundo()
        desenhar_inimigos()
        desenhar_projeteis_3d()
        desenhar_minimapa()
        desenhar_arma()
        desenhar_mira()
        desenhar_hud()
        desenhar_game_over()

    elif estado_jogo == "vitoria":
        tela.fill(PRETO)
        desenhar_mundo()
        desenhar_minimapa()
        desenhar_arma()
        desenhar_mira()
        desenhar_hud()
        desenhar_vitoria()

    elif estado_jogo == "menu":
        pygame.mouse.set_visible(True)
        pygame.event.set_grab(False)
        desenhar_menu()

    pygame.display.flip()

parar_musica()
pygame.quit()
sys.exit()