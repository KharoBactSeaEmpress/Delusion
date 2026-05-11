import pygame
import sys
import os
import cv2
from intro1 import run_intro
 
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Delusion")

clock = pygame.time.Clock()

try:
    font_title  = pygame.font.Font("fonts/horror.ttf", 100)
    font_button = pygame.font.Font("fonts/horror.ttf", 70)
    font_small  = pygame.font.Font("fonts/horror.ttf", 42)
except:
    font_title  = pygame.font.SysFont(None, 100)
    font_button = pygame.font.SysFont(None, 70)
    font_small  = pygame.font.SysFont(None, 42)

cap = cv2.VideoCapture("background.mp4")

pygame.mixer.music.load("SFX/mountain-ash.mp3")
pygame.mixer.music.set_volume(0.4)
pygame.mixer.music.play(-1)

game_beaten = os.path.exists("game_beaten.flag")

def draw_text_with_shadow(surface, text, font, x, y,
                          color=(255, 255, 255), shadow_color=(0, 0, 0), offset=4):
    shadow_surf = font.render(text, True, shadow_color)
    surface.blit(shadow_surf, shadow_surf.get_rect(center=(x + offset, y + offset)))
    text_surf = font.render(text, True, color)
    surface.blit(text_surf, text_surf.get_rect(center=(x, y)))


def draw_divider(surface, y, color=(180, 160, 220), width=200, thickness=2):
    pygame.draw.line(surface, color,
                     (WIDTH // 2 - width, y), (WIDTH // 2 + width, y), thickness)


def get_video_frame():
    ret, frame = cap.read()
    if not ret:
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        ret, frame = cap.read()
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frame = cv2.resize(frame, (WIDTH, HEIGHT))
    return pygame.surfarray.make_surface(frame.swapaxes(0, 1))


def fade_out():
    fade_surf = pygame.Surface((WIDTH, HEIGHT))
    fade_surf.fill((0, 0, 0))
    pygame.mixer.music.fadeout(2000)
    for alpha in range(0, 256, 4):
        frame_surf = get_video_frame()
        screen.blit(frame_surf, (0, 0))
        draw_text_with_shadow(screen, "DELUSION", font_title,
                              WIDTH // 2, 200, color=(220, 200, 255))
        draw_divider(screen, 250)
        fade_surf.set_alpha(alpha)
        screen.blit(fade_surf, (0, 0))
        pygame.display.flip()
        clock.tick(60)
    screen.fill((0, 0, 0))
    pygame.display.flip()
    pygame.time.delay(800)


def launch_story():
    fade_out()
    cap.release()
    run_intro()


def launch_endless_level1():
    fade_out()
    cap.release()
    from delusion import run_game
    run_game(endless=True)


def launch_endless_level2():
    fade_out()
    cap.release()
    from delusion_level2 import run_level2
    run_level2(buff="none", endless=True)

class Button:
    def __init__(self, text, cx, cy, font=None):
        self.text = text
        self.cx   = cx
        self.cy   = cy
        self.font = font or font_button
        # Build rect from rendered size for accurate hover detection
        sample = self.font.render(text, True, (255, 255, 255))
        self.rect = sample.get_rect(center=(cx, cy))
        self.rect.inflate_ip(20, 10)

    def draw(self, surface):
        hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        color   = (255, 210, 160) if hovered else (210, 200, 220)
        draw_text_with_shadow(surface, self.text, self.font,
                              self.cx, self.cy, color)

    def is_clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and
                event.button == 1 and
                self.rect.collidepoint(event.pos))



if game_beaten:
    start_button    = Button("START", WIDTH // 2, 330)
    endless1_button = Button("ENDLESS  LVL 1", WIDTH // 2, 440, font=font_small)
    endless2_button = Button("ENDLESS  LVL 2", WIDTH // 2, 530, font=font_small)
    exit_button     = Button("EXIT", WIDTH // 2, 630)
else:
    start_button    = Button("START", WIDTH // 2, 420)
    exit_button     = Button("EXIT",  WIDTH // 2, 530)
    endless1_button = None
    endless2_button = None

running = True
while running:
    frame_surf = get_video_frame()
    screen.blit(frame_surf, (0, 0))

    draw_text_with_shadow(screen, "DELUSION", font_title,
                          WIDTH // 2, 200, color=(220, 200, 255))
    draw_divider(screen, 250)

    start_button.draw(screen)
    exit_button.draw(screen)

    if game_beaten:
        endless1_button.draw(screen)
        endless2_button.draw(screen)

        lbl = font_small.render("— ENDLESS MODE —", True, (160, 140, 200))
        screen.blit(lbl, lbl.get_rect(center=(WIDTH // 2, 400)))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            cap.release()
            pygame.quit()
            sys.exit()

        if start_button.is_clicked(event):
            launch_story()

        if exit_button.is_clicked(event):
            cap.release()
            pygame.quit()
            sys.exit()

        if game_beaten:
            if endless1_button.is_clicked(event):
                launch_endless_level1()
            if endless2_button.is_clicked(event):
                launch_endless_level2()

    pygame.display.flip()
    clock.tick(60)

cap.release()
pygame.quit()
sys.exit()