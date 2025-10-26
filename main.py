import pygame, sys, random, os, glob
from settings import *

# --- Initialize ---
pygame.init()
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540  # 16:9 ratio
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Bird Deluxe 🐤")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 32, bold=True)

# --- Load Images (no color fallbacks) ---
def load_image(name, scale=None):
    path = os.path.join('assets', name)
    if not os.path.exists(path):
        print(f"⚠️ Missing image: {name}")
        sys.exit(1)
    img = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(img, scale) if scale else img

background = load_image("background-day.png", (SCREEN_WIDTH, SCREEN_HEIGHT))
base_img = load_image("base.png", (SCREEN_WIDTH, 100))
pipe_img = load_image("pipe-green.png", (80, 400))

# Bird frames (for animation)
bird_frames = []
pattern = os.path.join('assets', 'skeleton-01_fly_*.png')
for p in sorted(glob.glob(pattern)):
    bird_frames.append(load_image(os.path.basename(p), (50, 35)))
if not bird_frames:
    bird_frames = [load_image("skeleton-01_fly_00.png", (50, 35))]

# --- Game Variables ---
bird_x = 150
bird_y = SCREEN_HEIGHT // 2
bird_vel = 0
bird_frame_index = 0
bird_animation_time = 0

pipes = []
score = 0
high_score = 0
game_over = False
game_started = False

SPAWN_PIPE = pygame.USEREVENT
pygame.time.set_timer(SPAWN_PIPE, 1500)

# --- Functions ---
def draw_bird(y):
    frame = bird_frames[int(bird_frame_index)]
    rotated = pygame.transform.rotate(frame, -bird_vel * 3)
    screen.blit(rotated, (bird_x, int(y)))

def create_pipe():
    top_height = random.randint(50, SCREEN_HEIGHT - PIPE_GAP - 150)
    pipe_bottom = pipe_img
    pipe_top = pygame.transform.flip(pipe_img, False, True)
    top_rect = pipe_top.get_rect(midbottom=(SCREEN_WIDTH, top_height))
    bottom_rect = pipe_bottom.get_rect(midtop=(SCREEN_WIDTH, top_height + PIPE_GAP))
    return {'top': top_rect, 'bottom': bottom_rect, 'scored': False}

def move_pipes(pipes):
    for p in pipes:
        p['top'].centerx -= PIPE_SPEED
        p['bottom'].centerx -= PIPE_SPEED
    return [p for p in pipes if p['top'].right > 0]

def draw_pipes(pipes):
    for p in pipes:
        screen.blit(pygame.transform.flip(pipe_img, False, True), p['top'])
        screen.blit(pipe_img, p['bottom'])

def check_collision(pipes, bird_rect):
    for p in pipes:
        if bird_rect.colliderect(p['top']) or bird_rect.colliderect(p['bottom']):
            return True
    return bird_rect.bottom >= SCREEN_HEIGHT - 100 or bird_rect.top <= 0

def reset_game():
    global bird_y, bird_vel, pipes, score, game_over, game_started
    bird_y = SCREEN_HEIGHT // 2
    bird_vel = 0
    pipes = []
    score = 0
    game_over = False
    game_started = False

# --- Main Loop ---
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if not game_started:
                    game_started = True
                elif game_over:
                    reset_game()
                else:
                    bird_vel = FLAP_STRENGTH

            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()

        if event.type == SPAWN_PIPE and game_started and not game_over:
            pipes.append(create_pipe())

    # --- Game Logic ---
    if game_started and not game_over:
        bird_vel += GRAVITY
        bird_y += bird_vel

        bird_animation_time += 1
        if bird_animation_time >= 8:
            bird_frame_index = (bird_frame_index + 1) % len(bird_frames)
            bird_animation_time = 0

        pipes = move_pipes(pipes)
        current_frame = bird_frames[int(bird_frame_index)]
        bird_rect = current_frame.get_rect(topleft=(bird_x, bird_y))
        game_over = check_collision(pipes, bird_rect)

        for p in pipes:
            if p['top'].right < bird_x and not p['scored']:
                score += 1
                p['scored'] = True
                if score > high_score:
                    high_score = score

    # --- Drawing ---
    screen.blit(background, (0, 0))
    draw_pipes(pipes)
    screen.blit(base_img, (0, SCREEN_HEIGHT - 100))
    draw_bird(bird_y)

    # Score display
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (20, 10))

    high_score_text = font.render(f"High Score: {high_score}", True, (255, 255, 255))
    screen.blit(high_score_text, (SCREEN_WIDTH - high_score_text.get_width() - 20, 10))

    # Start or Game Over screen
    if not game_started:
        title = font.render("🐤 Flappy Bird Deluxe 🐤", True, (255, 255, 255))
        msg = font.render("Press SPACE to Start", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 40)))
        screen.blit(msg, msg.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20)))
    elif game_over:
        msg = font.render("Game Over! Press SPACE", True, (255, 255, 255))
        screen.blit(msg, msg.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2)))

    pygame.display.flip()
    clock.tick(FPS)
