#Создай собственный Шутер!
from pygame import *
from random import randint
font.init()

#создай окно игры
SCREEN_W = 700
SCREEN_H = 500
window = display.set_mode((SCREEN_W, SCREEN_H))
display.set_caption("Шутер")

clock = time.Clock()
dt = 0

#задай фон сцены

background = transform.scale(image.load("galaxy.jpg"), (SCREEN_W, SCREEN_H))

mixer.init()
mixer.music.load("space.ogg")
mixer.music.play()
mixer.music.set_volume(0.6)

fire = mixer.Sound("fire.ogg")

class GameSprite(sprite.Sprite):
    def __init__(self, filename, x, y, w, h):
        super().__init__()
        self.image = transform.scale(image.load(filename), (w, h))
        self.rect = Rect(x, y, w, h)
    def draw(self):
        window.blit(self.image, (self.rect.x, self.rect.y))

class Player(GameSprite):
    def __init__(self, filename, x, y, w, h, speed):
        super().__init__(filename, x, y, w, h)
        self.speed = speed
        self.ammo = 7
        self.reload_time = 2
        self.is_reloading = False
        self.reload = 0

    def update(self, dt):
        keys = key.get_pressed()

        if keys[K_a] and self.rect.x > 0:
            self.rect.x -= self.speed * dt
        if keys[K_d] and self.rect.x < SCREEN_W - self.rect.w:
            self.rect.x += self.speed * dt
        
        if self.is_reloading:
            self.reload += dt
            if self.reload > self.reload_time:
                self.ammo = 5
                self.is_reloading = False

    def reset(self):
        self.rect.centerx = SCREEN_W/2
        self.rect.bottom = SCREEN_H - 15
        self.ammo = 7
        self.is_reloading = False

    def start_reload(self):
        self.ammo = 0
        self.is_reloading = True
        self.reload = 0

    def fire(self):

        if self.ammo > 0:
            
            bullet = Bullet("bullet.png", 5, 10, 80)
            bullet.rect.centerx = self.rect.centerx
            bullet.rect.y = self.rect.top
            fire.play()
            bullets.add(bullet)

            self.ammo -= 1

class Enemy(GameSprite):
    def __init__(self, filename, x, y, w, h, speed):
        super().__init__(filename, x, y, w, h)
        self.speed = speed
        self.reset()

    def reset(self):
        self.rect.x = randint(0, SCREEN_W- self.rect.w)
        self.rect.y = randint(-200, -self.rect.h)

    def update(self):
        global lose_score
        self.rect.y += self.speed * dt
        if self.rect.y > SCREEN_H:
            lose_score += 1
            self.reset()

class Asteroid(GameSprite):
    def __init__(self, filename, x, y, w, h, speed):
        super().__init__(filename, x, y, w, h)
        self.speed = speed
        self.reset()

    def reset(self):
        self.rect.x = randint(0, SCREEN_W- self.rect.w)
        self.rect.y = randint(-200, -self.rect.h)

    def update(self):
        self.rect.y += self.speed * dt
        if self.rect.y > SCREEN_H:
            self.reset()

class Bullet(GameSprite):
    def __init__(self, filename, w, h, speed):
        super().__init__(filename, 1, 1, w, h)
        self.speed = speed

    def update(self):

        self.rect.y -= self.speed * dt
        if self.rect.y < - self.rect.h:
            self.kill()

enemies = sprite.Group()
enemies.add(Enemy("ufo.png", 1, 1, 50, 25, 75))
enemies.add(Enemy("ufo.png", 1, 1, 50, 25, 75))
enemies.add(Enemy("ufo.png", 1, 1, 50, 25, 75))
enemies.add(Enemy("ufo.png", 1, 1, 50, 25, 75))
enemies.add(Enemy("ufo.png", 1, 1, 50, 25, 75))
enemies.add(Enemy("ufo.png", 1, 1, 50, 25, 75))

asteroids = sprite.Group()
asteroids.add(Asteroid("asteroid.png", 1, 1, 25, 25, 65))
asteroids.add(Asteroid("asteroid.png", 1, 1, 25, 25, 65))

bullets = sprite.Group()

player = Player("rocket.png", 30, 435, 40, 60, 200)
player.reset()

def text_paint(text, color, x=SCREEN_W/2, y=SCREEN_H/2, size=40):
    img = font.Font(None, size).render(text, True, color)
    rect = img.get_rect()
    window.blit(img, (x - rect.w/2, y - rect.h/2))

def score_paint(text, x, y, color):
    img = font.Font(None, 30).render(text, True, color)
    window.blit(img, (x, y))

def text_paint_rt(text, color, x=SCREEN_W/2, y=SCREEN_H/2, size=40):
    img = font.Font(None, size).render(text, True, color)
    rect = img.get_rect()
    window.blit(img, (x - rect.w, y))

lose_score = 0
score = 0

finish = False
result = ""
game = True
while game != False:

#обработай событие «клик по кнопке "Закрыть окно"»

    for evt in event.get():

        if evt.type == QUIT:
            game = False

        if evt.type == KEYDOWN:
            if finish:
                finish = False
                player.reset()
                score = 0
                lose_score = 0
                for enemy in enemies:
                    enemy.reset()
                for asteroid in asteroids:
                    asteroid.reset()
                bullets.empty()

            elif evt.key == K_SPACE:
                player.fire()
            
            elif evt.key == K_r:
                player.start_reload()

    if not finish:

        player.update(dt)
        enemies.update()
        bullets.update()
        asteroids.update()

        collided = sprite.groupcollide(enemies, bullets, False, True)
        for enemy in collided:
            score += 1
            enemy.reset()

        if sprite.spritecollide(player, enemies, False):
            finish = True
            result = "lose"

        if sprite.spritecollide(player, asteroids, False):
            finish = True
            result = "lose"

        if score >= 10:
            finish = True
            result = "win"

        if lose_score > 3:
            finish = True
            result = "lose"

    window.blit(background, (0, 0))

    player.draw()
    enemies.draw(window)
    bullets.draw(window)
    asteroids.draw(window)

    score_paint(f"Счёт: {score}", 10, 10, (255, 255, 255))
    score_paint(f"Пропущено: {lose_score}", 10, 30, (255, 255, 255))
    text_paint_rt(f"Боеприпасы: {player.ammo} / 7", (255, 255, 255), SCREEN_W-10, 10, 30)

    if player.is_reloading:
        text_paint("Перезарядка...", (255, 50, 255), SCREEN_W/2, SCREEN_H-50)

    if finish:
        if result == "win":
            text_paint("Победа!", (0, 255, 255))
        if result == "lose":
            text_paint("Проигрыш:(", (255, 0, 100))

    display.update()
    dt = clock.tick(120)/1000
