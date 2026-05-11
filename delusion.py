def run_game(endless=False):
    import pygame
    import random
    import math
    import sys

    pygame.init()
    pygame.mixer.init()

    WIDTH, HEIGHT = 1280, 720
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Level 0")

    clock = pygame.time.Clock()

    background = pygame.image.load("background2.jpg").convert()
    background = pygame.transform.scale(background, (WIDTH, HEIGHT))
    enemy_img = pygame.image.load("enemy.png").convert_alpha()
    enemy_img = pygame.transform.scale(enemy_img, (200, 200))
    enemy2_img = pygame.image.load("enemy1.png").convert_alpha()
    enemy2_img = pygame.transform.scale(enemy2_img, (200, 200))

    try:
        jumpscare_img = pygame.image.load("jumpscare.png").convert()
        jumpscare_img = pygame.transform.scale(jumpscare_img, (WIDTH, HEIGHT))
    except:
        jumpscare_img = None

    try:
        jumpscare_sound = pygame.mixer.Sound("SFX/jumpscare.wav")
    except:
        try:
            jumpscare_sound = pygame.mixer.Sound("SFX/jumpscare.mp3")
        except:
            jumpscare_sound = None

    ambience            = pygame.mixer.Sound("SFX/night-of-the-dead.mp3")
    real_noise_sound    = pygame.mixer.Sound("SFX/real_noise.wav")
    fake_noise_sound    = pygame.mixer.Sound("SFX/fake_noise.wav")
    catch_sound         = pygame.mixer.Sound("SFX/catch.wav")
    leave_sound         = pygame.mixer.Sound("SFX/enemy_leave.wav")
    focus_sound         = pygame.mixer.Sound("SFX/focus_sound.wav")
    flashlight_sound    = pygame.mixer.Sound("SFX/flashlight.wav")
    enemy2_noise_sound  = pygame.mixer.Sound("SFX/robotic_groan_3.wav")
    enemy2_leave_sound  = pygame.mixer.Sound("SFX/Robotic_bass.wav")
    heartbeat_slow      = pygame.mixer.Sound("SFX/heartbeat_slow.wav")
    heartbeat_medium    = pygame.mixer.Sound("SFX/heartbeat_medium.wav")
    heartbeat_fast      = pygame.mixer.Sound("SFX/heartbeat_fast.wav")

    try:
        dialogue_tick = pygame.mixer.Sound("SFX/dialogue_tick.mp3")
        dialogue_tick.set_volume(0)
    except:
        dialogue_tick = None

    font          = pygame.font.SysFont(None, 30)
    font_tutorial = pygame.font.SysFont(None, 38)
    font_pause    = pygame.font.SysFont(None, 80)
    font_pause_sub = pygame.font.SysFont(None, 45)

    def run_tutorial():
        ambience.set_volume(0.4)
        ambience.play(-1)

        tutorial_lines = [
            "Hold the Left Mouse Button (LMB) to turn on your flashlight.",
            "The ghost will make real noises and fake noises.",
            "If the ghost makes a real noise, shine your light and find it.",
            "Keep your light on it until it goes away.",
            "It will try to drain your flashlight battery.",
            "Don't be fooled by its fake footsteps.",
            "WARNING: Some ghosts are harmed by light.",
            "If you shine your light on those ones... you lose.",
            "Find the ghost 10 times and maybe they'll talk to you.",
        ]

        def check_skip():
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    return True
            return False

        def typewriter(text, speed=4):
            i, frame = 0, 0
            while True:
                if check_skip():
                    return "skip"
                screen.blit(background, (0, 0))
                darkness = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                darkness.fill((0, 0, 0, 200))
                screen.blit(darkness, (0, 0))
                frame += 1
                if frame % speed == 0 and i < len(text):
                    i += 1
                    if dialogue_tick and text[i-1] not in (" ",".",",","!","?"):
                        dialogue_tick.play()
                shown = text[:i]
                surf = font_tutorial.render(shown, True, (255, 255, 255))
                rect = surf.get_rect(midbottom=(WIDTH // 2, HEIGHT - 120))
                screen.blit(surf, rect)
                if i >= len(text):
                    prompt = font.render("SPACE to continue", True, (160, 160, 160))
                    screen.blit(prompt, prompt.get_rect(midbottom=(WIDTH // 2, HEIGHT - 80)))
                pygame.display.flip()
                clock.tick(60)
                if i >= len(text):
                    while True:
                        if check_skip():
                            return
                        for event in pygame.event.get():
                            if event.type == pygame.QUIT:
                                pygame.quit(); sys.exit()
                        clock.tick(60)
                    return

        for line in tutorial_lines:
            if typewriter(line) == "skip":
                break

        fade_surf = pygame.Surface((WIDTH, HEIGHT))
        fade_surf.fill((0, 0, 0))
        for alpha in range(0, 256, 5):
            screen.blit(background, (0, 0))
            fade_surf.set_alpha(alpha)
            screen.blit(fade_surf, (0, 0))
            pygame.display.flip(); clock.tick(60)
        pygame.time.delay(500)
        for alpha in range(255, -1, 5):
            screen.blit(background, (0, 0))
            fade_surf.set_alpha(alpha)
            screen.blit(fade_surf, (0, 0))
            pygame.display.flip(); clock.tick(60)

    run_tutorial()

    flashlight_radius = 100
    flashlight_on     = False
    flashlight_prev   = False

    battery    = 100
    drain_rate = 0.01
    mouse_sensitivity = 0.2

    enemy_pos          = None
    enemy_active       = False
    enemy_rect         = None
    enemy_timer        = 0
    enemy_time_limit   = 320
    enemy_expose_timer = 0
    expose_required    = 180

    enemy2_pos         = None
    enemy2_active      = False
    enemy2_rect        = None
    enemy2_lit_timer   = 0
    enemy2_safe_timer  = 0
    enemy2_time_limit  = 360
    enemy2_timer       = 0
    lit_kill_threshold = 180
    enemy2_spawn_timer = random.randint(600, 900)

    enemy_found_count = 8
    noise_timer       = random.randint(180, 360)

    focusing          = False
    fake_mouse        = [WIDTH // 2, HEIGHT // 2]
    current_heartbeat = None

    ambience.set_volume(0.4)
    ambience.play(-1)

    def apply_difficulty(found_count):
        nonlocal enemy_time_limit, expose_required, drain_rate
        nonlocal enemy2_time_limit, lit_kill_threshold
        tier = found_count // 2
        enemy_time_limit   = max(120, 320 - tier * 40)
        expose_required    = max(60,  180 - tier * 24)
        drain_rate         = min(0.06, 0.01 + tier * 0.01)
        enemy2_time_limit  = max(180, 360 - tier * 30)
        lit_kill_threshold = max(60,  180 - tier * 24)

    def play_heartbeat(new_sound):
        nonlocal current_heartbeat
        if current_heartbeat != new_sound:
            if current_heartbeat:
                current_heartbeat.fadeout(300)
            new_sound.play(-1)
            current_heartbeat = new_sound

    def play_jumpscare():
        pygame.mixer.stop()
        if jumpscare_sound: jumpscare_sound.play()
        start = pygame.time.get_ticks()
        while pygame.time.get_ticks() - start < 2500:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
            if jumpscare_img:
                screen.blit(jumpscare_img, (0, 0))
            else:
                screen.fill((200, 0, 0))
                msg = font_pause.render("BOO!", True, (255, 255, 255))
                screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
            pygame.display.flip(); clock.tick(60)
        fade_surf = pygame.Surface((WIDTH, HEIGHT))
        fade_surf.fill((0, 0, 0))
        for a in range(0, 256, 8):
            if jumpscare_img: screen.blit(jumpscare_img, (0, 0))
            else: screen.fill((200, 0, 0))
            fade_surf.set_alpha(a); screen.blit(fade_surf, (0, 0))
            pygame.display.flip(); clock.tick(60)

    paused          = False
    settings_open   = False
    dragging_slider = False
    sensitivity_slider_rect = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 20, 300, 10)

    def sens_to_x(s):
        norm = (s - 0.05) / 0.45
        return int(sensitivity_slider_rect.x + norm * sensitivity_slider_rect.width)

    def x_to_sens(x):
        norm = (x - sensitivity_slider_rect.x) / sensitivity_slider_rect.width
        return 0.05 + max(0.0, min(1.0, norm)) * 0.45

    def draw_pause_menu():
        ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 180)); screen.blit(ov, (0, 0))
        if not settings_open:
            t = font_pause.render("PAUSED", True, (220, 200, 255))
            screen.blit(t, t.get_rect(center=(WIDTH//2, HEIGHT//2 - 110)))
            for txt, y in [("ESC  -  Resume", HEIGHT//2 - 10),
                            ("S    -  Settings", HEIGHT//2 + 60),
                            ("Q    -  Quit",     HEIGHT//2 + 130)]:
                s = font_pause_sub.render(txt, True, (200, 200, 200))
                screen.blit(s, s.get_rect(center=(WIDTH//2, y)))
        else:
            t = font_pause.render("SETTINGS", True, (220, 200, 255))
            screen.blit(t, t.get_rect(center=(WIDTH//2, HEIGHT//2 - 130)))
            lbl = font_pause_sub.render(
                f"Mouse Sensitivity: {mouse_sensitivity:.2f}", True, (255,255,255))
            screen.blit(lbl, lbl.get_rect(center=(WIDTH//2, HEIGHT//2 - 30)))
            pygame.draw.rect(screen, (100,100,100), sensitivity_slider_rect, border_radius=5)
            fw = sens_to_x(mouse_sensitivity) - sensitivity_slider_rect.x
            pygame.draw.rect(screen, (180,140,255),
                pygame.Rect(sensitivity_slider_rect.x, sensitivity_slider_rect.y,
                            fw, sensitivity_slider_rect.height), border_radius=5)
            pygame.draw.circle(screen, (220,200,255),
                (sens_to_x(mouse_sensitivity), sensitivity_slider_rect.centery), 14)
            b = font_pause_sub.render("B  -  Back", True, (200,200,200))
            screen.blit(b, b.get_rect(center=(WIDTH//2, HEIGHT//2 + 100)))

    running   = True
    game_over = False

    while running:
        real_mouse   = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if settings_open: settings_open = False
                    else: paused = not paused
                if paused:
                    if not settings_open:
                        if event.key == pygame.K_s: settings_open = True
                        if event.key == pygame.K_q:
                            pygame.quit(); sys.exit()
                    else:
                        if event.key == pygame.K_b: settings_open = False
            if paused and settings_open:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    hx = sens_to_x(mouse_sensitivity)
                    hr = pygame.Rect(hx-14, sensitivity_slider_rect.centery-14, 28, 28)
                    if hr.collidepoint(event.pos) or sensitivity_slider_rect.collidepoint(event.pos):
                        dragging_slider = True
                if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    dragging_slider = False

        if paused and settings_open and dragging_slider:
            mouse_sensitivity = x_to_sens(pygame.mouse.get_pos()[0])

        if paused:
            screen.blit(background, (0, 0))
            draw_pause_menu()
            pygame.display.flip(); clock.tick(60)
            continue

        if mouse_pressed[0] and battery > 0:
            flashlight_on = True
            battery -= drain_rate
        else:
            flashlight_on = False

        if flashlight_on and not flashlight_prev:
            flashlight_sound.play()
        flashlight_prev = flashlight_on
        battery = max(0, min(100, battery))

        fake_mouse[0] += (real_mouse[0] - fake_mouse[0]) * mouse_sensitivity
        fake_mouse[1] += (real_mouse[1] - fake_mouse[1]) * mouse_sensitivity

        if enemy_found_count < 10 and not enemy_active:
            noise_timer -= 1
            if noise_timer <= 0:
                if random.random() < 0.6:
                    enemy_pos = [random.randint(100, WIDTH-100),
                                 random.randint(100, HEIGHT-100)]
                    enemy_rect = enemy_img.get_rect(center=enemy_pos)
                    enemy_active       = True
                    enemy_timer        = enemy_time_limit
                    enemy_expose_timer = 0
                    real_noise_sound.play()
                else:
                    fake_noise_sound.play()
                tier = enemy_found_count // 2
                noise_timer = random.randint(max(60, 400-tier*60), max(120, 600-tier*80))

        if enemy_active:
            enemy_timer -= 0.25
            if enemy_timer <= 0:
                if current_heartbeat: current_heartbeat.stop()
                game_over = True
                running   = False
                break

        if not enemy2_active:
            enemy2_spawn_timer -= 1
            if enemy2_spawn_timer <= 0:
                enemy2_pos = [random.randint(100, WIDTH-100),
                              random.randint(100, HEIGHT-100)]
                enemy2_rect        = enemy2_img.get_rect(center=enemy2_pos)
                enemy2_active      = True
                enemy2_timer       = enemy2_time_limit
                enemy2_lit_timer   = 0
                enemy2_safe_timer  = 90
                enemy2_noise_sound.play()
                enemy2_spawn_timer = random.randint(500, 800)

        if enemy2_active:
            enemy2_timer -= 1
            if enemy2_safe_timer > 0: enemy2_safe_timer -= 1
            dist2    = math.hypot(fake_mouse[0]-enemy2_pos[0], fake_mouse[1]-enemy2_pos[1])
            in_light2 = flashlight_on and dist2 < flashlight_radius
            if in_light2:
                enemy2_lit_timer += 1
            else:
                enemy2_lit_timer = max(0, enemy2_lit_timer - 2)
            if enemy2_lit_timer >= lit_kill_threshold and enemy2_safe_timer <= 0:
                if current_heartbeat: current_heartbeat.stop()
                game_over = True
                running   = False
                break
            if enemy2_timer <= 0:
                enemy2_active    = False
                enemy2_lit_timer = 0
                enemy2_leave_sound.play()

        screen.blit(background, (0, 0))

        if enemy_active:
            dist     = math.hypot(fake_mouse[0]-enemy_pos[0], fake_mouse[1]-enemy_pos[1])
            in_light = flashlight_on and dist < flashlight_radius
            if in_light:
                if not focusing:
                    focus_sound.play(-1); focusing = True
            else:
                if focusing:
                    focus_sound.fadeout(200); focusing = False
            if in_light:
                enemy_expose_timer += 1
                enemy_pos[0] += random.randint(-2, 2)
                enemy_pos[1] += random.randint(-2, 2)
            else:
                enemy_expose_timer = 0
            enemy_rect.center = enemy_pos
            screen.blit(enemy_img, enemy_rect)
            if enemy_expose_timer >= expose_required:
                enemy_found_count = min(enemy_found_count + 1, 10)
                enemy_active       = False
                catch_sound.play(); leave_sound.play()
                enemy_expose_timer = 0
                if enemy_found_count % 2 == 0:
                    apply_difficulty(enemy_found_count)

        if enemy2_active:
            enemy2_rect.center = enemy2_pos
            screen.blit(enemy2_img, enemy2_rect)
            if enemy2_lit_timer > 60:
                warning = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                intensity = min(120, int((enemy2_lit_timer / lit_kill_threshold) * 120))
                warning.fill((180, 0, 0, intensity))
                screen.blit(warning, (0, 0))

        if enemy_found_count >= 9:   play_heartbeat(heartbeat_fast)
        elif enemy_found_count >= 7: play_heartbeat(heartbeat_medium)
        elif enemy_found_count >= 5: play_heartbeat(heartbeat_slow)

        if enemy_found_count >= 10:
            running = False
            break

        darkness = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        darkness.fill((0, 0, 0, 253))
        if flashlight_on:
            pygame.draw.circle(darkness, (0, 0, 0, 0),
                               (int(fake_mouse[0]), int(fake_mouse[1])),
                               flashlight_radius)
        screen.blit(darkness, (0, 0))

        screen.blit(font.render(f"Battery: {int(battery)}%", True, (255,255,255)), (10,10))



        #DITOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO TESTING TESTING 
        #alisin to pag di na need, wala talagang point ung fake noise if andito ito
        screen.blit(font.render(f"Found: {enemy_found_count}/10", True, (255,255,255)), (10,40))



        
        if enemy_active:
            screen.blit(font.render(f"Time: {int(enemy_timer//60)}", True, (255,50,50)), (10,70))
        hint = font.render("ESC - Pause", True, (120,120,120))
        screen.blit(hint, (WIDTH - hint.get_width() - 10, 10))

        pygame.display.flip()
        clock.tick(60)

    if game_over:
        play_jumpscare()

    pygame.mixer.stop()
    pygame.display.quit()

    if endless:
        run_game(endless=True)
        return

    if game_over:
        _back_to_main()
    else:
        from intro2 import run_intro2
        run_intro2()

    return


def _back_to_main():
    import subprocess, sys, os
    python = sys.executable
    os.execv(python, [python, "main.py"])