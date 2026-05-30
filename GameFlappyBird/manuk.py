import pygame
import random
import os
import sys
import urllib.request

ASSETS = {
    # Gambar
    "bg.png": "https://raw.githubusercontent.com/samuelcust/flappy-bird-assets/master/sprites/background-day.png",
    "base.png": "https://raw.githubusercontent.com/samuelcust/flappy-bird-assets/master/sprites/base.png",
    "pipe.png": "https://raw.githubusercontent.com/samuelcust/flappy-bird-assets/master/sprites/pipe-green.png",
    "bird1.png": "https://raw.githubusercontent.com/samuelcust/flappy-bird-assets/master/sprites/yellowbird-downflap.png",
    "bird2.png": "https://raw.githubusercontent.com/samuelcust/flappy-bird-assets/master/sprites/yellowbird-midflap.png",
    "bird3.png": "https://raw.githubusercontent.com/samuelcust/flappy-bird-assets/master/sprites/yellowbird-upflap.png",
    # Suara Asli
    "wing.wav": "https://raw.githubusercontent.com/samuelcust/flappy-bird-assets/master/audio/wing.wav",
    "point.wav": "https://raw.githubusercontent.com/samuelcust/flappy-bird-assets/master/audio/point.wav",
    "hit.wav": "https://raw.githubusercontent.com/samuelcust/flappy-bird-assets/master/audio/hit.wav"
}

if not os.path.exists("assets"):
    os.makedirs("assets")

print("Mengecek aset gambar dan suara...")
for filename, url in ASSETS.items():
    filepath = os.path.join("assets", filename)
    if not os.path.exists(filepath):
        print(f"Mendownload {filename}...")
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response, open(filepath, 'wb') as out_file:
                out_file.write(response.read())
        except Exception as e:
            print(f"Gagal mendownload {filename}. Pastikan ada koneksi internet! Error: {e}")
print("Aset siap! Memulai game...\n")

pygame.init()
pygame.mixer.init() 

SCALE = 1.5
WIDTH = int(288 * SCALE)
HEIGHT = int(512 * SCALE)
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird Asli - Pygame")
clock = pygame.time.Clock()

def load_and_scale(path, scale_factor):
    img = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(img, (int(img.get_width() * scale_factor), int(img.get_height() * scale_factor)))

bg_img = load_and_scale("assets/bg.png", SCALE)
base_img = load_and_scale("assets/base.png", SCALE)

raw_pipe = pygame.image.load("assets/pipe.png").convert_alpha()
pipe_width = int(raw_pipe.get_width() * SCALE)
pipe_img = pygame.transform.scale(raw_pipe, (pipe_width, 800)) 

bird_imgs = [
    load_and_scale("assets/bird1.png", SCALE),
    load_and_scale("assets/bird2.png", SCALE),
    load_and_scale("assets/bird3.png", SCALE)
]

base_y = HEIGHT - base_img.get_height()

try:
    sound_wing = pygame.mixer.Sound("assets/wing.wav")
    sound_point = pygame.mixer.Sound("assets/point.wav")
    sound_hit = pygame.mixer.Sound("assets/hit.wav")
    
    sound_wing.set_volume(0.5)
    sound_point.set_volume(0.5)
    sound_hit.set_volume(0.5)
except Exception as e:
    print(f"Peringatan: Gagal memuat file suara. Error: {e}")

    class DummySound:
        def play(self): pass
    sound_wing = DummySound()
    sound_point = DummySound()
    sound_hit = DummySound()

class Bird:
    def __init__(self):
        self.x = WIDTH // 3
        self.y = HEIGHT // 2
        self.velocity = 0
        self.gravity = 0.25 * SCALE
        self.jump_strength = -4.5 * SCALE
        
        self.images = bird_imgs
        self.frame_index = 0
        self.anim_timer = 0
        self.image = self.images[self.frame_index]
        self.rect = self.image.get_rect(center=(self.x, self.y))

    def jump(self):
        self.velocity = self.jump_strength
        sound_wing.play() 

    def update(self):
        self.velocity += self.gravity
        self.y += self.velocity
        self.rect.centery = int(self.y)
        
        self.anim_timer += 1
        if self.anim_timer > 5:
            self.frame_index = (self.frame_index + 1) % 3
            self.anim_timer = 0
        self.image = self.images[self.frame_index]

    def draw(self, surface):
        angle = -self.velocity * 3
        angle = max(-90, min(angle, 25)) 
        rotated_image = pygame.transform.rotate(self.image, angle)
        new_rect = rotated_image.get_rect(center=self.rect.center)
        surface.blit(rotated_image, new_rect.topleft)

class Pipe:
    def __init__(self, x):
        self.x = x
        self.speed = 3 * SCALE
        self.passed = False
        
        self.gap_size = int(120 * SCALE)
        min_y = int(100 * SCALE)
        max_y = base_y - int(100 * SCALE) - self.gap_size
        self.bottom_y = random.randint(min_y, max_y)
        self.top_y = self.bottom_y - self.gap_size
        
        self.image_bottom = pipe_img
        self.image_top = pygame.transform.flip(pipe_img, False, True)
        
        self.rect_bottom = self.image_bottom.get_rect(topleft=(self.x, self.bottom_y))
        self.rect_top = self.image_top.get_rect(bottomleft=(self.x, self.top_y))

    def update(self):
        self.x -= self.speed
        self.rect_bottom.x = int(self.x)
        self.rect_top.x = int(self.x)

    def draw(self, surface):
        surface.blit(self.image_bottom, self.rect_bottom)
        surface.blit(self.image_top, self.rect_top)

class Game:
    def __init__(self):
        self.active = False
        self.game_over = False
        self.score = 0
        self.font_big = pygame.font.SysFont("Impact", int(50 * SCALE))
        self.font_small = pygame.font.SysFont("Impact", int(20 * SCALE))
        self.base_scroll = 0
        self.base_speed = 3 * SCALE
        
        self.bird = Bird()
        self.pipes = []
        self.spawn_timer = 0

    def reset(self):
        self.active = True
        self.game_over = False
        self.bird = Bird()
        self.pipes = []
        self.score = 0

    def set_game_over(self):
  
        if not self.game_over:
            sound_hit.play() 
            self.game_over = True

    def update(self):
        if not self.game_over:
            self.base_scroll -= self.base_speed
            if abs(self.base_scroll) > 24 * SCALE:
                self.base_scroll = 0

        if self.active and not self.game_over:
            self.bird.update()
            
            self.spawn_timer += 1
            if self.spawn_timer > 90:
                self.pipes.append(Pipe(WIDTH + 50))
                self.spawn_timer = 0

            for pipe in self.pipes:
                pipe.update()
                
                if self.bird.rect.colliderect(pipe.rect_top) or self.bird.rect.colliderect(pipe.rect_bottom):
                    self.set_game_over()
            
                if pipe.rect_bottom.right < self.bird.rect.left and not pipe.passed:
                    self.score += 1
                    pipe.passed = True
                    sound_point.play() 

            self.pipes = [pipe for pipe in self.pipes if pipe.rect_bottom.right > 0]

            if self.bird.rect.bottom >= base_y or self.bird.rect.top <= 0:
                self.set_game_over()

    def draw_text_with_outline(self, text, font, color, x, y):
        outline = font.render(text, True, (0, 0, 0))
        surf = font.render(text, True, color)
        
        screen.blit(outline, (x - 2, y))
        screen.blit(outline, (x + 2, y))
        screen.blit(outline, (x, y - 2))
        screen.blit(outline, (x, y + 2))
        screen.blit(surf, (x, y))

    def draw(self):
        screen.blit(bg_img, (0, 0))
        
        for pipe in self.pipes:
            pipe.draw(screen)
            
        screen.blit(base_img, (self.base_scroll, base_y))
        self.bird.draw(screen)
        
        if not self.active and not self.game_over:
            teks = "TEKAN SPASI"
            w, h = self.font_big.size(teks)
            self.draw_text_with_outline(teks, self.font_big, (255, 255, 255), WIDTH//2 - w//2, HEIGHT//2 - h//2)
            
        elif self.game_over:
            teks1 = "GAME OVER"
            teks2 = "SPASI UNTUK ULANG"
            w1, h1 = self.font_big.size(teks1)
            w2, h2 = self.font_small.size(teks2)
            self.draw_text_with_outline(teks1, self.font_big, (255, 200, 50), WIDTH//2 - w1//2, HEIGHT//2 - 40)
            self.draw_text_with_outline(teks2, self.font_small, (255, 255, 255), WIDTH//2 - w2//2, HEIGHT//2 + 20)
        
        score_text = str(self.score)
        sw, sh = self.font_big.size(score_text)
        self.draw_text_with_outline(score_text, self.font_big, (255, 255, 255), WIDTH//2 - sw//2, 50)

        pygame.display.update()

game = Game()

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if not game.active or game.game_over:
                    game.reset()
                    game.bird.jump() 
                else:
                    game.bird.jump()

    game.update()
    game.draw()
    clock.tick(FPS)