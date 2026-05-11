import pygame
import sys

def run_intro2():
    pygame.init()
    speech = pygame.mixer.Sound("SFX/MouthwashingSpeech.mp3")
    speech.set_volume(0.1)
    speech.play()

    WIDTH, HEIGHT = 1280, 720
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Intro 2")

    clock = pygame.time.Clock()
    font      = pygame.font.SysFont(None, 40)
    font_name = pygame.font.SysFont(None, 36)

    try:
        dialogue_tick = pygame.mixer.Sound("SFX/dialogue_tick.mp3")
        dialogue_tick.set_volume(0.25)
    except:
        dialogue_tick = None

    def check_events():
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return "skip"
        return None

    def draw_scene(shown_text, speaker=None, ghost_color=(180, 160, 255)):

        screen.fill((0, 0, 0))
        if speaker:
            label = font_name.render(speaker, True, ghost_color)
            screen.blit(label, label.get_rect(midbottom=(WIDTH // 2, HEIGHT - 145)))
        surf = font.render(shown_text, True, (255, 255, 255))
        screen.blit(surf, surf.get_rect(midbottom=(WIDTH // 2, HEIGHT - 100)))
        pygame.display.flip()

    def typewriter(text, speaker=None, delay=4000, speed=2,
                   ghost_color=(180, 160, 255), tick=True):
        i, frame = 0, 0
        while True:
            if check_events() == "skip":
                return "skip"
            frame += 1
            if frame % speed == 0 and i < len(text):
                i += 1
                if tick and dialogue_tick and text[i-1] not in (" ", ".", ",", "!", "?", "…"):
                    dialogue_tick.play()
            draw_scene(text[:i], speaker=speaker, ghost_color=ghost_color)
            clock.tick(60)
            if i >= len(text):
                pygame.time.delay(delay)
                return

    def choice(prompt, option1, option2, speaker=None):
        while True:
            if check_events() == "skip":
                return "skip"

            screen.fill((0, 0, 0))
            if speaker:
                label = font_name.render(speaker, True, (180, 160, 255))
                screen.blit(label, label.get_rect(midbottom=(WIDTH // 2, HEIGHT - 230)))

            p  = font.render(prompt,          True, (200, 200, 200))
            o1 = font.render("[1]  " + option1, True, (160, 220, 160))
            o2 = font.render("[2]  " + option2, True, (220, 160, 160))

            screen.blit(p,  p .get_rect(midbottom=(WIDTH // 2, HEIGHT - 170)))
            screen.blit(o1, o1.get_rect(midbottom=(WIDTH // 2, HEIGHT - 115)))
            screen.blit(o2, o2.get_rect(midbottom=(WIDTH // 2, HEIGHT -  70)))
            pygame.display.flip()
            clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1: return 1
                    if event.key == pygame.K_2: return 2

    def buff_flash(lines, color=(180, 160, 255)):
        for line in lines:
            for alpha in range(0, 256, 4):
                screen.fill((0, 0, 0))
                surf = font.render(line, True, color)
                surf.set_alpha(alpha)
                screen.blit(surf, surf.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
                pygame.display.flip()
                clock.tick(60)
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit(); sys.exit()
            pygame.time.delay(1800)

    truth = 0
    lie   = 0

    if typewriter("...", speaker="???") == "skip": pass
    if typewriter("You're the only one left alive.", speaker="???") == "skip": pass
    if typewriter("...", speaker="You") == "skip": pass
    if typewriter("We all died.  You survived.", speaker="???") == "skip": pass

    c = choice("What do you say?",
               "I'll release your souls.",
               "[Say sorry]")
    if c == "skip":
        pass
    elif c == 1:
        typewriter("I'll release your spirit.", speaker="You",
                   ghost_color=(200, 255, 200))
        typewriter("...Thank you.", speaker="???")
    else:
        typewriter("I'm sorry.", speaker="You",
                   ghost_color=(200, 255, 200))
        typewriter("Sorry won't do anything now.", speaker="???")

    typewriter("How are my family?", speaker="???")

    c = choice("Answer them?",
               "[Truth]  They're gone.",
               "[Lie]    They're okay.")
    if c == "skip":
        pass
    elif c == 1:
        truth += 1
        typewriter("They are gone…  They took their lives after what happened.",
                   speaker="You", ghost_color=(200, 255, 200))
        typewriter("...I see.", speaker="???")
    else:
        lie += 1
        typewriter("They're okay.  Slowly moving on from your death.",
                   speaker="You", ghost_color=(200, 255, 200))
        typewriter("...Thank you.", speaker="???")

    typewriter("Tell them I'm sorry.", speaker="???")
    typewriter("You've gained the final wish of 1/3 friends.", tick=False)
    typewriter("Your fear lessens.   -10 Panic", tick=False,
               ghost_color=(160, 255, 160))

    if truth >= 1:
        buff_flash([
            "You gave your friend the brutal truth.",
            "You feel Conviction.",
            "TRUTH:  No fake noises will deceive you in the next room.",
        ], color=(140, 220, 255))
        buff = "truth"
    else:
        buff_flash([
            "You chose to lie and give your friend peace.",
            "You feel Dissonance.",
            "LIE:  You are given more time to find the monster ahead.",
        ], color=(255, 160, 180))
        buff = "lie"

    pygame.display.quit()

    from delusion_level2 import run_level2
    run_level2(buff=buff)
    return