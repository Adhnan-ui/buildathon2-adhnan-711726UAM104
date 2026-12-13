
import pygame
import random
import sys
import math
import json
import os

pygame.init()

# Screen settings
WIDTH = 1000
HEIGHT = 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("GALAXY BATTLE")

clock = pygame.time.Clock()

# Colors
BLACK = (5, 5, 25)
WHITE = (255, 255, 255)
BLUE = (50, 150, 255)
CYAN = (0, 255, 255)
RED = (255, 50, 70)
YELLOW = (255, 220, 0)
GREEN = (50, 255, 100)
PURPLE = (180, 50, 255)

# Fonts
font = pygame.font.Font(None, 35)
big_font = pygame.font.Font(None, 80)

# Player
player = pygame.Rect(475, 570, 50, 60)
player_speed = 7

# Game variables
bullets = []
enemies = []
enemy_bullets = []
particles = []

score = 0
lives = 3
health = 100
level = 1

game_state = "menu"
shoot_delay = 0
enemy_timer = 0

# Stars
stars = []

for i in range(100):
    stars.append([
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.randint(1, 3)
    ])


def draw_text(text, font, color, x, y):
    image = font.render(text, True, color)
    rect = image.get_rect(center=(x, y))
    screen.blit(image, rect)


def reset_game():
    global score, lives, health, level
    global bullets, enemies, enemy_bullets
    global player, shoot_delay, enemy_timer

    score = 0
    lives = 3
    health = 100
    level = 1

    bullets = []
    enemies = []
    enemy_bullets = []

    player.center = (WIDTH // 2, HEIGHT - 80)

    shoot_delay = 0
    enemy_timer = 0


def create_enemy():
    x = random.randint(30, WIDTH - 60)

    enemy = pygame.Rect(x, -60, 45, 45)

    enemies.append(enemy)


def create_explosion(x, y):
    for i in range(15):
        particles.append([
            x, y,
            random.uniform(-4, 4),
            random.uniform(-4, 4),
            random.randint(15, 30)
        ])


def draw_player():
    x = player.centerx
    y = player.centery

    # Engine flame
    pygame.draw.polygon(
        screen, YELLOW,
        [(x - 10, y + 20),
         (x, y + 45),
         (x + 10, y + 20)]
    )

    # Spaceship body
    pygame.draw.polygon(
        screen, BLUE,
        [(x, y - 35),
         (x + 25, y + 20),
         (x, y + 12),
         (x - 25, y + 20)]
    )

    pygame.draw.polygon(
        screen, CYAN,
        [(x, y - 35),
         (x + 25, y + 20),
         (x, y + 12),
         (x - 25, y + 20)],
        3
    )

    pygame.draw.circle(screen, WHITE, (x, y), 6)


def draw_enemy(enemy):
    x = enemy.centerx
    y = enemy.centery

    pygame.draw.polygon(
        screen, RED,
        [(x, y + 25),
         (x + 25, y - 20),
         (x, y - 10),
         (x - 25, y - 20)]
    )

    pygame.draw.circle(screen, YELLOW, (x, y), 5)


def update_stars():
    for star in stars:
        star[1] += star[2]

        if star[1] > HEIGHT:
            star[0] = random.randint(0, WIDTH)
            star[1] = 0

        pygame.draw.circle(
            screen, WHITE,
            (star[0], star[1]), 1
        )


def draw_hud():
    draw_text(
        "SCORE: " + str(score),
        font, WHITE, 110, 30
    )

    draw_text(
        "LIVES: " + str(lives),
        font, YELLOW, 850, 30
    )

    draw_text(
        "LEVEL: " + str(level),
        font, CYAN, 500, 30
    )

    # Health bar
    pygame.draw.rect(
        screen, RED,
        (400, 55, 200, 15)
    )

    pygame.draw.rect(
        screen, GREEN,
        (400, 55, health * 2, 15)
    )


def update_particles():
    for particle in particles[:]:

        particle[0] += particle[2]
        particle[1] += particle[3]
        particle[4] -= 1

        if particle[4] <= 0:
            particles.remove(particle)
        else:
            pygame.draw.circle(
                screen, YELLOW,
                (int(particle[0]), int(particle[1])), 3
            )


# Main game loop
running = True

while running:

    clock.tick(60)

    screen.fill(BLACK)

    update_stars()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            if game_state == "menu":

                if event.key == pygame.K_RETURN:
                    reset_game()
                    game_state = "playing"

            elif game_state == "game_over":

                if event.key == pygame.K_r:
                    reset_game()
                    game_state = "playing"

    if game_state == "menu":

        draw_text(
            "GALAXY BATTLE",
            big_font, CYAN,
            WIDTH // 2, 220
        )

        draw_text(
            "SPACE SHOOTER GAME",
            font, WHITE,
            WIDTH // 2, 310
        )

        draw_text(
            "PRESS ENTER TO START",
            font, YELLOW,
            WIDTH // 2, 420
        )

        draw_text(
            "MOVE: ARROW KEYS / WASD",
            font, GREEN,
            WIDTH // 2, 490
        )

        draw_text(
            "SHOOT: SPACE",
            font, GREEN,
            WIDTH // 2, 535
        )

    elif game_state == "playing":

        keys = pygame.key.get_pressed()

        # Player movement
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.x -= player_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.x += player_speed

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            player.y -= player_speed

        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            player.y += player_speed

        player.clamp_ip(screen.get_rect())

        # Shooting
        if shoot_delay > 0:
            shoot_delay -= 1

        if keys[pygame.K_SPACE] and shoot_delay == 0:

            bullets.append(
                pygame.Rect(player.centerx - 4,
                            player.top - 15, 8, 20)
            )

            bullets.append(
                pygame.Rect(player.centerx - 20,
                            player.top + 5, 7, 17)
            )

            bullets.append(
                pygame.Rect(player.centerx + 13,
                            player.top + 5, 7, 17)
            )

            shoot_delay = 12

        # Enemy generation
        enemy_timer += 1

        if enemy_timer > max(15, 50 - level * 4):
            create_enemy()
            enemy_timer = 0

        # Increase difficulty
        level = 1 + score // 200

        # Move bullets
        for bullet in bullets[:]:

            bullet.y -= 12

            if bullet.bottom < 0:
                bullets.remove(bullet)

        # Move enemies
        for enemy in enemies[:]:

            enemy.y += 3 + level

            if enemy.top > HEIGHT:
                enemies.remove(enemy)

            elif enemy.colliderect(player):

                enemies.remove(enemy)
                health -= 30

        # Bullet collision
        for bullet in bullets[:]:

            for enemy in enemies[:]:

                if bullet.colliderect(enemy):

                    if bullet in bullets:
                        bullets.remove(bullet)

                    if enemy in enemies:
                        enemies.remove(enemy)

                    score += 10

                    create_explosion(
                        enemy.centerx,
                        enemy.centery
                    )

                    break

        # Draw bullets
        for bullet in bullets:

            pygame.draw.rect(
                screen, CYAN,
                bullet, border_radius=5
            )

            pygame.draw.rect(
                screen, WHITE,
                bullet.inflate(-4, -5)
            )

        # Draw enemies
        for enemy in enemies:
            draw_enemy(enemy)

        # Draw player
        draw_player()

        # Draw explosions
        update_particles()

        # HUD
        draw_hud()

        # Check health
        if health <= 0:

            lives -= 1
            health = 100
            player.center = (WIDTH // 2, HEIGHT - 80)

            enemies.clear()
            enemy_bullets.clear()

            if lives <= 0:
                game_state = "game_over"

    elif game_state == "game_over":

        draw_text(
            "GAME OVER",
            big_font, RED,
            WIDTH // 2, 230
        )

        draw_text(
            "FINAL SCORE: " + str(score),
            font, WHITE,
            WIDTH // 2, 330
        )

        draw_text(
            "PRESS R TO RESTART",
            font, YELLOW,
            WIDTH // 2, 420
        )

        draw_text(
            "PRESS ESC TO EXIT",
            font, CYAN,
            WIDTH // 2, 480
        )

    pygame.display.update()


pygame.quit()
sys.exit()
