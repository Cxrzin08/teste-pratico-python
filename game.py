from pygame import Rect
import pgzrun

WIDTH = 800
HEIGHT = 600
GRAVITY = 0.5
GAME_STATE = "menu"
MUSIC_ON = True

platforms = [
    Rect(0, 550, 800, 50),
    Rect(200, 400, 200, 20),
    Rect(400, 300, 200, 20)
]

buttons = [
    Rect(300, 200, 200, 50),
    Rect(300, 300, 200, 50),
    Rect(300, 400, 200, 50)
]

class Player:
    def __init__(self, pos):
        self.rect = Rect(pos[0], pos[1], 32, 32)
        self.vy = 0
        self.on_ground = False
        self.facing_right = True
        self.is_moving = False
        self.images_right = ["hero_run1", "hero_run2", "hero_run3", "hero_run4"]
        self.images_left = ["hero_run1_left", "hero_run2_left", "hero_run3_left", "hero_run4_left"]
        self.frame = 0
        self.frame_timer = 0

    def update(self):
        self.is_moving = False
        if keyboard.left:
            self.rect.x -= 3
            self.is_moving = True
            self.facing_right = False
        elif keyboard.right:
            self.rect.x += 3
            self.is_moving = True
            self.facing_right = True

        if (keyboard.space or keyboard.up) and self.on_ground:
            self.vy = -13
            self.on_ground = False
            if MUSIC_ON:
                sounds.jump.play()

        self.vy += GRAVITY
        self.rect.y += self.vy

        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform) and self.vy > 0:
                self.rect.bottom = platform.top
                self.vy = 0
                self.on_ground = True
                break

        self.rect.clamp_ip(Rect(0, 0, WIDTH, HEIGHT))
        self.update_animation()

    def update_animation(self):
        if self.is_moving:
            self.frame_timer += 0.1
            if self.frame_timer >= 1:
                self.frame_timer = 0
                self.frame = (self.frame % 3) + 1
        else:
            self.frame = 0

    def draw(self):
        images = self.images_right if self.facing_right else self.images_left
        screen.blit(images[int(self.frame)], self.rect)


class Enemy:
    def __init__(self, pos):
        self.start_pos = pos
        self.rect = Rect(pos[0], pos[1], 32, 32)
        self.vx = 2
        self.vy = 0
        self.images = ["enemy_patrol1", "enemy_patrol2"]
        self.frame = 0
        self.frame_timer = 0
        self.alive = True

    def update(self):
        if not self.alive:
            return

        self.rect.x += self.vx
        self.vy += GRAVITY
        self.rect.y += self.vy

        for platform in platforms:
            if self.rect.colliderect(platform) and self.vy >= 0:
                self.rect.bottom = platform.top
                self.vy = 0
                if self.rect.left <= platform.left:
                    self.rect.left = platform.left
                    self.vx *= -1
                elif self.rect.right >= platform.right:
                    self.rect.right = platform.right
                    self.vx *= -1
                break

        self.update_animation()

    def update_animation(self):
        if len(self.images) > 1:
            self.frame_timer += 0.1
            if self.frame_timer >= 1:
                self.frame_timer = 0
                self.frame = (self.frame + 1) % 2

    def draw(self):
        if self.alive:
            screen.blit(self.images[self.frame], self.rect)

    def reset(self):
        self.rect.topleft = self.start_pos
        self.vx = 2
        self.vy = 0
        self.alive = True
        self.frame = 0
        self.frame_timer = 0


player = Player((100, 500))
enemies = [Enemy((250, 350)), Enemy((450, 250))]


def reset_game():
    global GAME_STATE
    GAME_STATE = "menu"
    player.rect.topleft = (100, 500)
    player.vy = 0
    player.on_ground = False
    player.facing_right = True
    player.is_moving = False
    player.frame = 0
    player.frame_timer = 0
    for enemy in enemies:
        enemy.reset()
    music.stop()


def update():
    global GAME_STATE

    if GAME_STATE == "game":
        player.update()

        for enemy in enemies:
            enemy.update()

        for enemy in enemies:
            if enemy.alive and player.rect.colliderect(enemy.rect):
                if player.vy > 0 and player.rect.bottom <= enemy.rect.top + 12:
                    enemy.alive = False
                    player.vy = -6
                    player.rect.bottom = enemy.rect.top
                else:
                    GAME_STATE = "game_over"
                    clock.schedule_unique(reset_game, 3.0)
                    return

        if all(not e.alive for e in enemies) and GAME_STATE == "game":
            GAME_STATE = "game_won"
            clock.schedule_unique(reset_game, 3.0)


def draw():
    screen.clear()

    if GAME_STATE == "menu":
        screen.fill((0, 0, 100))
        screen.draw.text("Platformer Game", (300, 100), fontsize=60, color="white")
        screen.draw.text("Start Game", (350, 220), fontsize=40, color="white")
        music_status = "ON" if MUSIC_ON else "OFF"
        screen.draw.text(f"Toggle Music ({music_status})", (320, 320), fontsize=40, color="white")
        screen.draw.text("Exit", (350, 420), fontsize=40, color="white")
    else:
        screen.fill((135, 206, 235))
        for platform in platforms:
            screen.draw.filled_rect(platform, (0, 128, 0))

        player.draw()

        for enemy in enemies:
            enemy.draw()

        if GAME_STATE == "game_over":
            screen.draw.text("Game Over!", (300, 300), fontsize=60, color="red")
        elif GAME_STATE == "game_won":
            screen.draw.text("You Win!", (300, 300), fontsize=60, color="green")


def on_mouse_down(pos):
    global GAME_STATE, MUSIC_ON
    if GAME_STATE == "menu":
        if buttons[0].collidepoint(pos):
            GAME_STATE = "game"
            if MUSIC_ON:
                music.play("background")
        elif buttons[1].collidepoint(pos):
            MUSIC_ON = not MUSIC_ON
            if not MUSIC_ON:
                music.stop()
        elif buttons[2].collidepoint(pos):
            exit()


pgzrun.go()
