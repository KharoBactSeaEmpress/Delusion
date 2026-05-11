import pygame
import sys
import cv2
from delusion import run_game

def run_intro():
    pygame.init()

    WIDTH, HEIGHT = 1280, 720
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Intro 1")

    clock = pygame.time.Clock()

    font_big = pygame.font.SysFont(None, 100)
    font_mid = pygame.font.SysFont(None, 70)
    font_small = pygame.font.SysFont(None, 40)

    cap = cv2.VideoCapture("background.mp4")

    def get_video_frame():
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = cap.read()
        if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame = cv2.resize(frame, (WIDTH, HEIGHT))
            return pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        return None

    pygame.mixer.music.load("SFX/radio_and_music.mp3")
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)

    dialogue_tick = pygame.mixer.Sound("SFX/dialogue_tick.mp3")
    dialogue_tick.set_volume(0.3)

    def check_skip():
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                cap.release()
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return True
        return False

    def draw_bg():
        frame_surf = get_video_frame()
        if frame_surf:
            screen.blit(frame_surf, (0, 0))
        else:
            screen.fill((0, 0, 0))
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))

    def fade_text(text, font):
        alpha = 0
        surf = font.render(text, True, (255, 255, 255))
        rect = surf.get_rect(center=(WIDTH // 2, HEIGHT // 2))

        for i in range(180):
            if check_skip():
                return "skip"

            draw_bg()

            if i < 90:
                alpha += 3
            else:
                alpha -= 3

            alpha = max(0, min(255, alpha))
            surf.set_alpha(alpha)
            screen.blit(surf, rect)

            pygame.display.flip()
            clock.tick(60)

    def typewriter(text, speed=2):
        i = 0
        frame_count = 0

        while True:
            if check_skip():
                return "skip"

            draw_bg()

            frame_count += 1
            if frame_count % speed == 0 and i < len(text):
                i += 1
                if text[i - 1] not in (" ", ".", ",", "!", "?"):
                    dialogue_tick.play()

            shown = text[:i]
            surf = font_small.render(shown, True, (255, 255, 255))
            rect = surf.get_rect(midbottom=(WIDTH // 2, HEIGHT - 120))
            screen.blit(surf, rect)

            pygame.display.flip()
            clock.tick(60)

            if i >= len(text):
                return

    def wait(ms, last_text):
        timer = 0
        while timer < ms:
            if check_skip():
                return "skip"

            draw_bg()

            surf = font_small.render(last_text, True, (255, 255, 255))
            rect = surf.get_rect(midbottom=(WIDTH // 2, HEIGHT - 120))
            screen.blit(surf, rect)

            pygame.display.flip()
            clock.tick(60)

            timer += 1000 / 60

    def go_to_game():
        pygame.mixer.music.fadeout(1500)
        pygame.time.delay(1500)
        cap.release()
        pygame.display.quit()
        run_game()

    if fade_text("Chapter 1", font_big) == "skip":
        go_to_game()
        return

    if fade_text("Survivor's Guilt", font_mid) == "skip":
        go_to_game()
        return

    lines = [
        "A month ago, all my friends were killed.",
        "They were never found.",
        "Meaning they never had a proper funeral.",
        "Their families were never able to see them again.",
        "...",
        "I've been hearing news.",
        "Ghosts haunt that town and ask to be released.",
        "I have to check that out.",
        "As I enter the room we once were in, I hear things.",
        "There are ghosts roaming around me.",
        "I've read that flashlights scare them away."
    ]

    for line in lines:
        if typewriter(line) == "skip":
            go_to_game()
            return
        if wait(2500, line) == "skip":
            go_to_game()
            return

    go_to_game()