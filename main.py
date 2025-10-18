import sys
import pygame

from terrain import load_terrain_txt
from player import Player
from render import draw_grid, draw_exit_button, exit_btn_rect
from camera import clamp_camera, screen_to_cell
from menu import run_menu
from config import (
    TILE_SIZE, START_ZOOM, MIN_ZOOM, MAX_ZOOM, PAN_SPEED,
    TERRAIN_COST, INF
)

def main():
    pygame.init()

    # Window: resizable; OS maximize button will control size
    info = pygame.display.Info()
    SCREEN_W, SCREEN_H = info.current_w, info.current_h
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.RESIZABLE)
    pygame.display.set_caption("Territorial — Main Menu")

    # ========= MENU =========
    map_path = run_menu(screen)
    if not map_path:
        pygame.quit()
        sys.exit(0)

    # ========= LOAD MAP =========
    terrain = load_terrain_txt(map_path)
    ROWS, COLS = len(terrain), len(terrain[0])
    owner = [[0 for _ in range(COLS)] for _ in range(ROWS)]
    MAP_W_BASE = COLS * TILE_SIZE
    MAP_H_BASE = ROWS * TILE_SIZE

    pygame.display.set_caption(f"Territorial — {map_path}")

    # Reusable overlay (recreate on resize)
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    clock = pygame.time.Clock()

    # Horizontal wrap only for world.txt (as you requested earlier)
    wrap_x = map_path.lower().endswith("world.txt")

    player = Player(wrap_x=wrap_x)
    current_colour = 2
    claims_per_frame = 10
    step_interval_frames = 4
    frame = 0

    zoom = START_ZOOM
    cam_x = MAP_W_BASE/2 - (SCREEN_W/zoom)/2
    cam_y = MAP_H_BASE/2 - (SCREEN_H/zoom)/2
    cam_x, cam_y = clamp_camera(cam_x, cam_y, zoom, SCREEN_W, SCREEN_H, MAP_W_BASE, MAP_H_BASE, wrap_x)

    font = pygame.font.SysFont(None, 20)
    running = True

    while running:
        dt = clock.get_time() / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.VIDEORESIZE:
                SCREEN_W, SCREEN_H = event.w, event.h
                screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.RESIZABLE)
                overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
                cam_x, cam_y = clamp_camera(cam_x, cam_y, zoom, SCREEN_W, SCREEN_H, MAP_W_BASE, MAP_H_BASE, wrap_x)

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if exit_btn_rect(SCREEN_W, SCREEN_H).collidepoint(event.pos):
                    running = False
                    continue
                mx, my = event.pos
                r, c = screen_to_cell(mx, my, cam_x, cam_y, zoom, ROWS, COLS, wrap_x)
                if 0 <= r < ROWS and 0 <= c < COLS:
                    if TERRAIN_COST.get(terrain[r][c], INF) < INF:
                        player.start_expand(terrain, owner, (r, c), current_colour)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: current_colour = 2
                if event.key == pygame.K_2: current_colour = 3
                if event.key == pygame.K_3: current_colour = 4
                if event.key == pygame.K_r:
                    for rr in range(ROWS):
                        for cc in range(COLS):
                            owner[rr][cc] = 0
                    player.fills.clear()
                    player.tick = 0
                if event.key in (pygame.K_q, pygame.K_e):
                    old_zoom = zoom
                    zoom = max(MIN_ZOOM, zoom / 1.1) if event.key == pygame.K_q else min(MAX_ZOOM, zoom * 1.1)
                    if zoom != old_zoom:
                        cx, cy = SCREEN_W * 0.5, SCREEN_H * 0.5
                        wcx = cam_x + cx / old_zoom
                        wcy = cam_y + cy / old_zoom
                        cam_x = wcx - cx / zoom
                        cam_y = wcy - cy / zoom
                        cam_x, cam_y = clamp_camera(cam_x, cam_y, zoom, SCREEN_W, SCREEN_H, MAP_W_BASE, MAP_H_BASE, wrap_x)

        # WASD
        keys = pygame.key.get_pressed()
        dx = dy = 0.0
        if keys[pygame.K_w]: dy -= 700.0 * dt
        if keys[pygame.K_s]: dy += 700.0 * dt
        if keys[pygame.K_a]: dx -= 700.0 * dt
        if keys[pygame.K_d]: dx += 700.0 * dt
        cam_x += dx; cam_y += dy
        cam_x, cam_y = clamp_camera(cam_x, cam_y, zoom, SCREEN_W, SCREEN_H, MAP_W_BASE, MAP_H_BASE, wrap_x)

        # expansion tick
        if frame % step_interval_frames == 0:
            player.step(terrain, owner, max_claims_per_fill=claims_per_frame)
        frame += 1

        # draw
        screen.fill((0,0,0))
        draw_grid(screen, overlay, terrain, owner, cam_x, cam_y, zoom, wrap_x=wrap_x)

        hud = (f"LMB expand | 1/2/3 color | R reset | WASD | Q/E zoom | "
               f"claims/frame={claims_per_frame} gap={step_interval_frames} | "
               f"zoom={zoom:.2f} wrapX={'ON' if wrap_x else 'OFF'}")
        txt = font.render(hud, True, (240,240,240))
        screen.blit(txt, (8, 8))
        draw_exit_button(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
