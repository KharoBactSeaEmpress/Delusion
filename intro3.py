def run_intro3():
    import pygame
    import sys
    pygame.init()
    pygame.mixer.init()
    pygame.mixer.music.stop()
    pygame.mixer.stop()

    WIDTH, HEIGHT = 1280, 720
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Outro")

    clock = pygame.time.Clock()
    font      = pygame.font.SysFont(None, 40)
    font_name = pygame.font.SysFont(None, 36)

    try:
        dialogue_tick = pygame.mixer.Sound("SFX/dialogue_tick.mp3")
        dialogue_tick.set_volume(0.25)
    except:
        dialogue_tick = None

    try:
        speech = pygame.mixer.Sound("SFX/intro3.mp3")
        speech.set_volume(0.08)
        speech.play()
    except:
        speech = None

    def check_events():
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return "skip"
        return None

    def draw_scene(shown_text, speaker=None, ghost_color=(180, 160, 255)):
        screen.fill((0, 0, 0))
        if speaker:
            label = font_name.render(speaker, True, ghost_color)
            screen.blit(label, label.get_rect(midbottom=(WIDTH//2, HEIGHT - 145)))
        surf = font.render(shown_text, True, (255, 255, 255))
        screen.blit(surf, surf.get_rect(midbottom=(WIDTH//2, HEIGHT - 100)))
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
                if tick and dialogue_tick and text[i-1] not in (" ",".",",","!","?","…"):
                    dialogue_tick.play()
            draw_scene(text[:i], speaker=speaker, ghost_color=ghost_color)
            clock.tick(60)
            if i >= len(text):
                pygame.time.delay(delay)
                return

    typewriter("...",speaker="???")
    typewriter("Why are you here?",  speaker="???")
    typewriter("I wanted to free your souls.", speaker="You")
    typewriter("...", speaker="???")
    typewriter("You know...", speaker="???")
    typewriter("You're really good at lying.",  speaker="???")
    typewriter("You probably think none of us know.",speaker="???")
    typewriter("But I know what you did.", speaker="???")
    typewriter("...", speaker="You")
    typewriter("You're the one who killed us..", speaker="???")
    typewriter("...", speaker="You")
    typewriter("You are right.", speaker=None,  tick=False)
    typewriter("I really am the one who led you all to your deaths.", speaker=None,  tick=False)
    typewriter("I just wanted to go here to confirm that I had really killed you all.", speaker=None,  tick=False)
    typewriter("[You did not gain the final wishes of 3 friends.]", speaker=None,  tick=False)
    typewriter("You sicken me, your grin is the same as it was when you killed us.", speaker="???")
    typewriter("....", speaker="You")
    typewriter("No one will ever see it anyway.", speaker="You")
    typewriter("No one will ever see it", speaker=None,  tick=False)
    typewriter("No one will see", speaker=None,  tick=False)
    typewriter("No one", speaker=None,  tick=False)

    pygame.mixer.fadeout(2500)
    fade_surf = pygame.Surface((WIDTH, HEIGHT))
    fade_surf.fill((0, 0, 0))
    for a in range(0, 256, 3):
        screen.fill((0, 0, 0))
        fade_surf.set_alpha(a)
        screen.blit(fade_surf, (0, 0))
        pygame.display.flip()
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

    pygame.time.delay(1500)


    _save_beaten()

    pygame.display.quit()
    pygame.mixer.stop()

    import os
    os.execv(__import__('sys').executable, [__import__('sys').executable, "main.py"])


def _save_beaten():
    try:
        with open("game_beaten.flag", "w") as f:
            f.write("1")
    except:
        pass