import pygame
import random
import sys

# Initialize
pygame.init()
pygame.mixer.init()
WIDTH, HEIGHT = 600, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🚀 Space Shooter")
clock = pygame.time.Clock()

# Load images
fire_sound = pygame.mixer.Sound("fire.wav")
player_img = pygame.image.load("player.png")
enemy_img = pygame.image.load("enemy.png")

background = pygame.image.load("back.jpg")
background = pygame.transform.scale(background, (WIDTH, HEIGHT))
# Create a dark overlay
dark_overlay = pygame.Surface((WIDTH, HEIGHT))
dark_overlay.set_alpha(128)  # 50% opacity
dark_overlay.fill((0, 0, 0))

# I your main game loop, before drawing anything else, draw the background
screen.blit(background, (0, 0))

# Resize images
player_img = pygame.transform.scale(player_img, (60, 60))
enemy_img = pygame.transform.scale(enemy_img, (50, 50))


# Player setup
player_x = WIDTH // 2 - 25
player_y = HEIGHT - 150  # Move player up from bottom
player_speed = 5

# Bullets
bullets = []
bullet_speed = 7

# Laser effect
laser_active = False
laser_frame = 0
laser_max_frames = 5  # Duration of laser effect

# Enemies
enemies = []
enemy_speed = 3
spawn_delay = 40

# Score
score = 0
font = pygame.font.SysFont("Arial", 30)
# Quick button setup
pause_size = 40
pause_rect = pygame.Rect(10, 40, pause_size, pause_size)
resume_rect = pygame.Rect(10 + pause_size + 10, 40, pause_size, pause_size)
pause_color = (100, 100, 100)
resume_color = (0, 180, 0)
pause_text = pygame.font.SysFont("Arial", 18).render("II", True, (255, 255, 255))
resume_text = pygame.font.SysFont("Arial", 18).render(">", True, (255, 255, 255))
game_paused = False

button_size = 40
button_rect = pygame.Rect(WIDTH - button_size - 10, 40, button_size, button_size)
button_color = (255, 0, 0) # red color
button_text = pygame.font.SysFont("Arial", 18).render("Q", True, (255, 255, 255))

def draw_player(x, y):
    screen.blit(player_img, (x, y))
    # Draw laser effect if active
    if laser_active:
        # Create a glowing laser effect under the ship
        laser_glow = pygame.Surface((30, 20), pygame.SRCALPHA)
        # Gradient from bright yellow in center to transparent red at edges
        for i in range(15):
            radius = 15 - i
            alpha = 255 - (i * 15)
            color = (255, 255 - i * 10, 0, alpha)
            pygame.draw.circle(laser_glow, color, (15, 10), radius)
        screen.blit(laser_glow, (x + 10, y + 50))

def draw_enemies():
    for enemy in enemies:
        screen.blit(enemy_img, (enemy[0], enemy[1]))

def draw_bullets():
    for bullet in bullets:
        # Change bullet to look more like laser beams
        pygame.draw.rect(screen, (255, 100, 0), bullet)  # Orange core
        pygame.draw.rect(screen, (255, 255, 0), (bullet.x, bullet.y, bullet.width, 2))  # Yellow highlight
fire_sound = pygame.mixer.Sound("fire.wav")
fire_sound.play()

def check_bullet_collision():
    global score
    for bullet in bullets[:]:
        for enemy in enemies[:]:
            bx, by, bw, bh = bullet
            ex, ey = enemy
            if pygame.Rect(bx, by, bw, bh).colliderect(pygame.Rect(ex, ey, 50, 50)):
                bullets.remove(bullet)
                enemies.remove(enemy)
                score += 1
                fire_sound.play()

def check_player_collision():
    player_rect = pygame.Rect(player_x, player_y, 50, 50)
    for enemy in enemies:
        enemy_rect = pygame.Rect(enemy[0], enemy[1], 50, 50)
        if player_rect.colliderect(enemy_rect):
            return True
    return False

# Game loop
frame = 0
running = True
while running:
    clock.tick(60)
    screen.blit(background, (0, 0))
    screen.blit(dark_overlay, (0, 0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        # Handle quick, pause, and resume button clicks
        if event.type == pygame.MOUSEBUTTONDOWN:
            if button_rect.collidepoint(event.pos):
                pygame.quit()
                sys.exit()
            if pause_rect.collidepoint(event.pos):
                game_paused = True
            if resume_rect.collidepoint(event.pos):
                game_paused = False


    if not game_paused:
        # Game logic and drawing
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player_x > 0:
            player_x -= player_speed
        if keys[pygame.K_RIGHT] and player_x < WIDTH - 50:
            player_x += player_speed
        if keys[pygame.K_SPACE]:
            if frame % 10 == 0:
                bullets.append(pygame.Rect(player_x + 22, player_y, 5, 10))
                laser_active = True
                laser_frame = 0
        else:
            laser_frame += 1
            if laser_frame >= laser_max_frames:
                laser_active = False

        for bullet in bullets[:]:
            bullet.y -= bullet_speed
            if bullet.y < 0:
                bullets.remove(bullet)

        if frame % spawn_delay == 0:
            enemy_x = random.randint(0, WIDTH - 50)
            enemies.append([enemy_x, -50])

        for enemy in enemies[:]:
            enemy[1] += enemy_speed
            if enemy[1] > HEIGHT:
                enemies.remove(enemy)

        check_bullet_collision()

        if check_player_collision():
            game_over_text = font.render("💀 Game Over!", True, (255, 0, 0))
            screen.blit(game_over_text, (WIDTH // 2 - 100, HEIGHT // 2))
            pygame.display.flip()
            pygame.time.delay(2000)
            pygame.quit()
            sys.exit()

        draw_player(player_x, player_y)
        draw_enemies()
        draw_bullets()

    # Draw pause and resume buttons
    pygame.draw.rect(screen, pause_color, pause_rect, border_radius=8)
    pygame.draw.rect(screen, resume_color, resume_rect, border_radius=8)
    screen.blit(pause_text, pause_text.get_rect(center=pause_rect.center))
    screen.blit(resume_text, resume_text.get_rect(center=resume_rect.center))

    # Draw quick button
    pygame.draw.rect(screen, button_color, button_rect, border_radius=8)
    text_rect = button_text.get_rect(center=button_rect.center)
    screen.blit(button_text, text_rect)

    # Score next to quick button
    score_str = f"Score: {score}"
    score_font = pygame.font.SysFont("Arial", 30, bold=True)
    score_text = score_font.render(score_str, True, (255, 255, 255))
    score_outline = score_font.render(score_str, True, (0, 0, 0))
    x = button_rect.left - score_text.get_width() - 15
    y = button_rect.top + (button_rect.height - score_text.get_height()) // 2
    for dx, dy in [(-2,0),(2,0),(0,-2),(0,2)]:
        screen.blit(score_outline, (x+dx, y+dy))
    screen.blit(score_text, (x, y))

    if game_paused:
        pause_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pause_overlay.fill((0, 0, 0, 120))
        pause_msg = score_font.render("PAUSED", True, (255, 255, 255))
        screen.blit(pause_overlay, (0, 0))
        screen.blit(pause_msg, ((WIDTH - pause_msg.get_width()) // 2, HEIGHT // 2 - 40))

    pygame.display.flip()
    frame += 1