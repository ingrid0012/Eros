import pgzrun
import random

size_w = 10
size_h = 10

WIDTH = size_w * 64
HEIGHT = size_h * 48

# Actores
bunny = Actor("bunny", (320, 300))
cat = Actor("cat", (2 * 64 + 32, 3 * 48 + 24))
cat.vx = 2

key = Actor("key")
cavern = Actor("cavern_bg")
platform = Actor("platform")

# Botones
button_play = Actor("button", (320, 200))
button_skins = Actor("button", (320, 250))
button_extra = Actor("button", (320, 150))
button_restart = Actor("button", (320, 250))

# Estados
mode = "menu"
key_collected = False

# Física
gravity = 1
jump_strengh = -15
bunny.vy = 0

# Mapa
my_map = [
    [2, 2, 2, 2, 2, 2, 2, 2, 2, 2],
    [2, 0, 0, 0, 0, 0, 0, 0, 0, 2],
    [2, 0, 0, 0, 0, 0, 0, 0, 0, 2],
    [2, 0, 1, 1, 1, 1, 1, 1, 0, 2],
    [2, 0, 0, 0, 0, 0, 0, 0, 1, 2],
    [2, 0, 1, 0, 0, 0, 1, 1, 1, 2],
    [2, 1, 1, 1, 0, 0, 0, 0, 0, 2],
    [2, 0, 0, 0, 0, 0, 0, 0, 0, 2],
    [2, 1, 1, 1, 1, 1, 1, 1, 1, 2],
    [2, 2, 2, 2, 2, 2, 2, 2, 2, 2]
]

def map_draw():
    for i in range(len(my_map)):
        for j in range(len(my_map[0])):
            if my_map[i][j] == 1:
                platform.left = platform.width * j
                platform.top = platform.height * i
                platform.draw()
            elif my_map[i][j] == 2:
                cavern.left = cavern.width * j
                cavern.top = cavern.height * i
                cavern.draw()

def draw():
    if mode == "menu":
        screen.clear()
        screen.blit("menu", (0, 0))
        button_play.draw()
        button_skins.draw()
        button_extra.draw()
        screen.draw.text("PLAY", center=button_play.pos, fontsize=30, color="black")
        screen.draw.text("SKINS", center=button_skins.pos, fontsize=30, color="black")

    elif mode == "game":
        screen.clear()
        screen.blit("bg", (0, 0))
        map_draw()
        cat.draw()
        bunny.draw()
        if not key_collected:
            key.draw()

    elif mode == "skins":
        screen.fill((20, 35, 20))

    elif mode == "game_over":
        screen.clear()
        screen.blit("bg", (0, 0))
        screen.draw.text("GAME OVER", center=(WIDTH//2, HEIGHT//3), fontsize=60, color="red")
        button_restart.draw()
        screen.draw.text("RESTART", center=button_restart.pos, fontsize=30, color="black")

    elif mode == "victory":
        screen.clear()
        screen.blit("bg", (0, 0))
        screen.draw.text("¡GANASTE!", center=(WIDTH//2, HEIGHT//3), fontsize=60, color="green")
        button_restart.draw()
        screen.draw.text("RESTART", center=button_restart.pos, fontsize=30, color="black")

def on_mouse_down(pos):
    global mode
    if mode == "menu":
        if button_play.collidepoint(pos):
            restart_game()
            mode = "game"
        elif button_skins.collidepoint(pos):
            mode = "skins"
    elif mode in ["game_over", "victory"]:
        if button_restart.collidepoint(pos):
            restart_game()
            mode = "game"

def on_key_down(key):
    if mode == "game":
        if key == keys.SPACE and bunny.vy == 0:
            bunny.vy = jump_strengh

def update():
    global mode, key_collected
    if mode == "game":
        # Movimiento conejo
        if keyboard.right:
            bunny.x += 5
        if keyboard.left:
            bunny.x -= 5

        # Gravedad conejo
        bunny.vy += gravity
        bunny.y += bunny.vy

        # Rectángulos
        bunny_rect = Rect((bunny.x - bunny.width/2, bunny.y - bunny.height/2), (bunny.width, bunny.height))
        cat_rect = Rect((cat.x - cat.width/2, cat.y - cat.height/2), (cat.width, cat.height))
        key_rect = Rect((key.x - key.width/2, key.y - key.height/2), (key.width, key.height))

        # Plataformas
        platform_rects = []
        for i in range(len(my_map)):
            for j in range(len(my_map[0])):
                if my_map[i][j] == 1:
                    plat_rect = Rect((j * platform.width, i * platform.height), (platform.width, platform.height))
                    platform_rects.append(plat_rect)

        # Colisión bunny con plataformas
        for p_rect in platform_rects:
            if bunny_rect.colliderect(p_rect) and bunny.vy >= 0:
                bunny.y = p_rect.top - bunny.height/2
                bunny.vy = 0

        # Patrullaje gato
        cat.x += cat.vx
        if cat.x < 2 * platform.width + platform.width / 2 or cat.x > 7 * platform.width + platform.width / 2:
            cat.vx *= -1

        # Límites
        bunny.x = max(bunny.width/2, min(WIDTH - bunny.width/2, bunny.x))
        bunny.y = max(bunny.height/2, min(HEIGHT - bunny.height/2, bunny.y))
        cat.x = max(cat.width/2, min(WIDTH - cat.width/2, cat.x))

        # Colisión gato - conejo
        if bunny_rect.colliderect(cat_rect):
            mode = "game_over"

        # Colisión conejo - llave
        if bunny_rect.colliderect(key_rect) and not key_collected:
            key_collected = True
            mode = "victory"

def restart_game():
    global key_collected
    bunny.pos = (320, 300)
    bunny.vy = 0
    cat.pos = (2 * platform.width + platform.width / 2, 3 * platform.height + platform.height / 2)
    cat.vx = 2
    key_collected = False

    # Posición aleatoria de la llave sobre plataformas
    platform_positions = []
    for i in range(len(my_map)):
        for j in range(len(my_map[0])):
            if my_map[i][j] == 1:
                x = j * platform.width + platform.width / 2
                y = i * platform.height + platform.height / 2
                platform_positions.append((x, y))

    key.pos = random.choice(platform_positions)

pgzrun.go()
