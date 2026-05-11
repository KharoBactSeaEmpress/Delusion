def run_level2(buff="none", endless=False):
    import pygame
    import random
    import sys
    import math

    pygame.init()
    pygame.mixer.init()
    pygame.mixer.music.stop()
    pygame.mixer.stop()

    WIDTH, HEIGHT = 1280, 720
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Level 1 — The Room")

    clock = pygame.time.Clock()

    try:
        background = pygame.image.load("background3.jpg").convert()
        background = pygame.transform.scale(background, (WIDTH, HEIGHT))
    except:
        background = pygame.Surface((WIDTH, HEIGHT))
        background.fill((180, 160, 140))

    try:
        enemy_img = pygame.image.load("enemy3.png").convert_alpha()
        enemy_img = pygame.transform.scale(enemy_img, (200, 200))
    except:
        enemy_img = None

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

    dir_sounds = {}
    for d in ("left", "right", "up"):
        try:
            dir_sounds[d] = pygame.mixer.Sound(f"SFX/dir_{d}.wav")
        except:
            try:
                dir_sounds[d] = pygame.mixer.Sound("SFX/real_noise.wav")
            except:
                dir_sounds[d] = None

    try:
        warn_sound = pygame.mixer.Sound("SFX/heartbeat_fast.wav")
        warn_sound.set_volume(0.8)
    except:
        warn_sound = None

    try:
        catch_sound = pygame.mixer.Sound("SFX/catch.wav")
        leave_sound = pygame.mixer.Sound("SFX/enemy_leave.wav")
    except:
        catch_sound = leave_sound = None

    try:
        heartbeat_slow   = pygame.mixer.Sound("SFX/heartbeat_slow.wav")
        heartbeat_medium = pygame.mixer.Sound("SFX/heartbeat_medium.wav")
        heartbeat_fast   = pygame.mixer.Sound("SFX/heartbeat_fast.wav")
    except:
        heartbeat_slow = heartbeat_medium = heartbeat_fast = None

    try:
        ambience = pygame.mixer.Sound("SFX/night-of-the-dead.mp3")
        ambience.set_volume(0.3)
        ambience.play(-1)
    except:
        ambience = None

    try:
        dialogue_tick = pygame.mixer.Sound("SFX/dialogue_tick.mp3")
        dialogue_tick.set_volume(0)
    except:
        dialogue_tick = None

    font           = pygame.font.SysFont(None, 30)
    font_tutorial  = pygame.font.SysFont(None, 38)
    font_pause     = pygame.font.SysFont(None, 80)
    font_pause_sub = pygame.font.SysFont(None, 45)
    font_dir       = pygame.font.SysFont(None, 110)
    font_warn      = pygame.font.SysFont(None, 55)

    BASE_CUE_WINDOW   = 180   
    BASE_CUE_INTERVAL = 420   
    FAKE_CHANCE       = 0.30

    if buff == "lie":
        cue_window   = int(BASE_CUE_WINDOW * 1.6)
        cue_interval = BASE_CUE_INTERVAL
        fake_chance  = FAKE_CHANCE
    elif buff == "truth":
        cue_window   = BASE_CUE_WINDOW
        cue_interval = BASE_CUE_INTERVAL
        fake_chance  = 0.0
    else:
        cue_window   = BASE_CUE_WINDOW
        cue_interval = BASE_CUE_INTERVAL
        fake_chance  = FAKE_CHANCE

    ZONE_M = 160
    zones = {
        "bottom": pygame.Rect(WIDTH//2 - 120, HEIGHT - ZONE_M, 240, ZONE_M),
        "left":   pygame.Rect(0,              HEIGHT//2 - 120, ZONE_M, 240),
        "right":  pygame.Rect(WIDTH - ZONE_M, HEIGHT//2 - 120, ZONE_M, 240),
        "up":     pygame.Rect(WIDTH//2 - 120, 0,               240, ZONE_M),
    }
    targets = {
        "bottom": (WIDTH//2,          HEIGHT - ZONE_M//2),
        "left":   (ZONE_M//2,         HEIGHT//2),
        "right":  (WIDTH - ZONE_M//2, HEIGHT//2),
        "up":     (WIDTH//2,          ZONE_M//2),
    }

    WARN_FRAMES = 120   
    KILL_FRAMES = 180   
    outside_timer    = 0      
    warning_played   = False  

    def scaled_window(found):
        return max(80, cue_window - (found // 2) * 20)

    def scaled_interval(found):
        return max(180, cue_interval - (found // 2) * 30)

    WINS_NEEDED        = 10
    enemy_found_count  = 0
    cue_timer          = cue_interval
    active_cue         = None
    cue_is_fake        = False
    cue_time_left      = 0
    enemy_show_timer   = 0
    ENEMY_SHOW_FRAMES  = 90
    transition_alpha   = 0
    FADE_SPEED         = 8
    current_heartbeat  = None

    def play_heartbeat(snd):
        nonlocal current_heartbeat
        if snd is None: return
        if current_heartbeat != snd:
            if current_heartbeat: current_heartbeat.fadeout(300)
            snd.play(-1)
            current_heartbeat = snd

    paused            = False
    settings_open     = False
    dragging_slider   = False
    mouse_sensitivity = 0.2
    sensitivity_slider_rect = pygame.Rect(WIDTH//2 - 150, HEIGHT//2 + 20, 300, 10)

    def sens_to_x(s):
        return int(sensitivity_slider_rect.x +
                   ((s - 0.05) / 0.45) * sensitivity_slider_rect.width)

    def x_to_sens(x):
        n = (x - sensitivity_slider_rect.x) / sensitivity_slider_rect.width
        return 0.05 + max(0.0, min(1.0, n)) * 0.45

    def draw_pause_menu():
        ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 190)); screen.blit(ov, (0, 0))
        if not settings_open:
            t = font_pause.render("PAUSED", True, (220, 200, 255))
            screen.blit(t, t.get_rect(center=(WIDTH//2, HEIGHT//2 - 110)))
            for txt, y in [("ESC  -  Resume",  HEIGHT//2 - 10),
                            ("S    -  Settings", HEIGHT//2 + 60),
                            ("Q    -  Quit",     HEIGHT//2 + 130)]:
                s = font_pause_sub.render(txt, True, (200,200,200))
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

    def play_jumpscare():
        pygame.mixer.stop()
        if jumpscare_sound: jumpscare_sound.play()
        start = pygame.time.get_ticks()
        while pygame.time.get_ticks() - start < 2500:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
            if jumpscare_img: screen.blit(jumpscare_img, (0,0))
            else:
                screen.fill((200,0,0))
                msg = font_pause.render("BOO!", True, (255,255,255))
                screen.blit(msg, msg.get_rect(center=(WIDTH//2, HEIGHT//2)))
            pygame.display.flip(); clock.tick(60)
        fade = pygame.Surface((WIDTH,HEIGHT)); fade.fill((0,0,0))
        for a in range(0, 256, 8):
            if jumpscare_img: screen.blit(jumpscare_img,(0,0))
            else: screen.fill((200,0,0))
            fade.set_alpha(a); screen.blit(fade,(0,0))
            pygame.display.flip(); clock.tick(60)

    def run_tutorial():
        tut_lines = [
            "You enter a well-lit room.",
            "Keep your cursor at the BOTTOM-MIDDLE of the screen.",
            "You will hear a direction:  LEFT, RIGHT, or UP.",
            "Move your cursor to that side of the screen.",
            "Do it quickly — or it finds you.",
            "WARNING: Some sounds may be fake. Stay alert.",
            "Find the ghost 10 times to hear its final wish.",
        ]

        def check_skip():
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    return True
            return False

        def typewriter_tut(text, speed=4):
            i, frame = 0, 0
            while True:
                if check_skip(): return "skip"
                screen.blit(background, (0,0))
                frame += 1
                if frame % speed == 0 and i < len(text):
                    i += 1
                    if dialogue_tick and text[i-1] not in (" ",".",",","!","?"):
                        dialogue_tick.play()
                surf = font_tutorial.render(text[:i], True, (255,255,255))
                screen.blit(surf, surf.get_rect(midbottom=(WIDTH//2, HEIGHT-120)))
                if i >= len(text):
                    p = font.render("SPACE to continue", True, (160,160,160))
                    screen.blit(p, p.get_rect(midbottom=(WIDTH//2, HEIGHT-80)))
                pygame.display.flip(); clock.tick(60)
                if i >= len(text):
                    while True:
                        if check_skip(): return
                        for ev in pygame.event.get():
                            if ev.type == pygame.QUIT:
                                pygame.quit(); sys.exit()
                        clock.tick(60)
                    return

        for line in tut_lines:
            if typewriter_tut(line) == "skip": break

        fade = pygame.Surface((WIDTH,HEIGHT)); fade.fill((0,0,0))
        for a in range(0,256,5):
            screen.blit(background,(0,0)); fade.set_alpha(a)
            screen.blit(fade,(0,0)); pygame.display.flip(); clock.tick(60)
        pygame.time.delay(400)
        for a in range(255,-1,-5):
            screen.blit(background,(0,0)); fade.set_alpha(a)
            screen.blit(fade,(0,0)); pygame.display.flip(); clock.tick(60)

    run_tutorial()

    DIR_LABELS = {"left": "◀  LEFT", "right": "RIGHT  ▶", "up": "▲  UP"}
    DIR_COLORS = {"left": (140,200,255), "right": (255,200,140), "up": (200,255,140)}

    def draw_direction_prompt(direction, time_left, window):
        label = DIR_LABELS.get(direction, direction.upper())
        color = DIR_COLORS.get(direction, (255,255,255))
        surf  = font_dir.render(label, True, color)
        screen.blit(surf, surf.get_rect(center=(WIDTH//2, HEIGHT//2)))
        bar_w = int((time_left / window) * (WIDTH - 80))
        pygame.draw.rect(screen, color,
                         pygame.Rect(40, HEIGHT-30, bar_w, 16), border_radius=8)

    def draw_crosshair(zone_key, alpha=180):
        cx, cy = targets[zone_key]
        s = pygame.Surface((60,60), pygame.SRCALPHA)
        pygame.draw.circle(s, (255,255,255,alpha), (30,30), 28, 3)
        pygame.draw.line(s, (255,255,255,alpha), (30,0),(30,60), 2)
        pygame.draw.line(s, (255,255,255,alpha), (0,30),(60,30), 2)
        screen.blit(s, s.get_rect(center=(cx,cy)))

    def draw_resting_zone(pulse=0.0):
        r = int(255 * pulse)
        g = int(255 * (1 - pulse * 0.8))
        b = int(255 * (1 - pulse))
        s = pygame.Surface((zones["bottom"].width, zones["bottom"].height),
                           pygame.SRCALPHA)
        s.fill((r, g, b, 35 + int(pulse * 60)))
        screen.blit(s, zones["bottom"].topleft)
        pygame.draw.rect(screen, (r, g, b, 120 + int(pulse * 100)),
                         zones["bottom"], 2, border_radius=8)

    fake_mouse = [WIDTH//2, HEIGHT - ZONE_M//2]
    running    = True
    game_over  = False

    while running:
        real_mouse = pygame.mouse.get_pos()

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
                    hr = pygame.Rect(hx-14, sensitivity_slider_rect.centery-14, 28,28)
                    if hr.collidepoint(event.pos) or \
                       sensitivity_slider_rect.collidepoint(event.pos):
                        dragging_slider = True
                if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    dragging_slider = False

        if paused and settings_open and dragging_slider:
            mouse_sensitivity = x_to_sens(pygame.mouse.get_pos()[0])

        if paused:
            screen.blit(background, (0,0))
            draw_pause_menu()
            pygame.display.flip(); clock.tick(60)
            continue

        fake_mouse[0] += (real_mouse[0] - fake_mouse[0]) * mouse_sensitivity
        fake_mouse[1] += (real_mouse[1] - fake_mouse[1]) * mouse_sensitivity
        fmx, fmy = int(fake_mouse[0]), int(fake_mouse[1])

        in_bottom = zones["bottom"].collidepoint(fmx, fmy)

        if active_cue is None:
            if not in_bottom:
                outside_timer += 1
                if outside_timer == WARN_FRAMES:
                    if warn_sound: warn_sound.play()
                    warning_played = True
                if outside_timer >= KILL_FRAMES:
                    if current_heartbeat: current_heartbeat.stop()
                    game_over = True
                    running   = False
                    break
            else:
                outside_timer  = 0
                warning_played = False

        else:
            outside_timer  = 0
            warning_played = False

        if active_cue is None:
            cue_timer -= 1
            if cue_timer <= 0:
                cue_is_fake = (fake_chance > 0) and (random.random() < fake_chance)
                direction   = random.choice(["left", "right", "up"])
                active_cue  = direction
                cue_time_left = scaled_window(enemy_found_count)

                if cue_is_fake:
                    wrong_dirs = [d for d in ("left","right","up") if d != direction]
                    snd = dir_sounds.get(random.choice(wrong_dirs))
                else:
                    snd = dir_sounds.get(direction)
                if snd: snd.play()

                cue_timer = scaled_interval(enemy_found_count)

        if active_cue is not None:
            if cue_is_fake:
                player_correct = in_bottom
            else:
                player_correct = zones[active_cue].collidepoint(fmx, fmy)

            cue_time_left -= 1

            if player_correct:
                enemy_found_count = min(enemy_found_count + 1, WINS_NEEDED)
                if catch_sound: catch_sound.play()
                if leave_sound: leave_sound.play()
                enemy_show_timer = ENEMY_SHOW_FRAMES
                active_cue       = None
            elif cue_time_left <= 0:
                if current_heartbeat: current_heartbeat.stop()
                game_over = True
                running   = False
                break

        if active_cue is not None:
            transition_alpha = min(200, transition_alpha + FADE_SPEED)
        else:
            transition_alpha = max(0, transition_alpha - FADE_SPEED)

        if enemy_found_count >= 9:   play_heartbeat(heartbeat_fast)
        elif enemy_found_count >= 7: play_heartbeat(heartbeat_medium)
        elif enemy_found_count >= 5: play_heartbeat(heartbeat_slow)

        if enemy_found_count >= WINS_NEEDED:
            running = False
            break

        screen.blit(background, (0,0))

        pulse = min(1.0, outside_timer / KILL_FRAMES) if active_cue is None else 0.0
        draw_resting_zone(pulse=pulse)

        if enemy_show_timer > 0:
            enemy_show_timer -= 1
            if enemy_img:
                tmp = enemy_img.copy()
                tmp.set_alpha(int(255 * enemy_show_timer / ENEMY_SHOW_FRAMES))
                screen.blit(tmp, tmp.get_rect(center=(WIDTH//2, HEIGHT//2-60)))

        if transition_alpha > 0:
            dark = pygame.Surface((WIDTH,HEIGHT), pygame.SRCALPHA)
            dark.fill((0,0,0, transition_alpha))
            screen.blit(dark,(0,0))

        if active_cue is not None:
            draw_direction_prompt(active_cue, cue_time_left,
                                  scaled_window(enemy_found_count))
            if not cue_is_fake:
                draw_crosshair(active_cue,
                               alpha=min(220, int(220 * cue_time_left /
                                                  scaled_window(enemy_found_count))))

        if active_cue is None and outside_timer >= WARN_FRAMES:
            warn_surf = font_warn.render("STAY IN THE ZONE!", True, (255, 80, 80))
            if (outside_timer // 10) % 2 == 0:
                screen.blit(warn_surf, warn_surf.get_rect(center=(WIDTH//2, HEIGHT//2 - 80)))

        pygame.draw.circle(screen, (255,255,255), (fmx,fmy), 8, 2)

        screen.blit(font.render(f"Found: {enemy_found_count}/{WINS_NEEDED}",
                                True, (255,255,255)), (10,10))
        if buff in ("truth","lie"):
            btxt  = "BUFF: No Fakes" if buff=="truth" else "BUFF: Extra Time"
            bcol  = (180,230,255)     if buff=="truth" else (255,200,180)
            screen.blit(font.render(btxt, True, bcol), (10,40))
        hint = font.render("ESC - Pause", True, (120,120,120))
        screen.blit(hint, (WIDTH - hint.get_width() - 10, 10))

        pygame.display.flip()
        clock.tick(60)

    if game_over:
        play_jumpscare()

    pygame.mixer.stop()
    pygame.display.quit()

    if endless:
        run_level2(buff=buff, endless=True)
        return

    if game_over:
        _back_to_main()
    else:
        from intro3 import run_intro3
        run_intro3()

    return


def _back_to_main():
    import subprocess, sys, os
    python = sys.executable
    os.execv(python, [python, "main.py"])