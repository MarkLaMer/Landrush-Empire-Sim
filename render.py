import pygame
from config import (
    TILE_SIZE, TERRAIN_COLOURS,
    OWNER_COLOURS, OWNER_ALPHA_LAND, OWNER_ALPHA_WATER, WATER_TERRAINS,
    X_BTN_SIZE, X_BTN_PADDING
)
from camera import visible_wrap_x_offsets

def draw_grid(surface, overlay, terrain, owner, cam_x, cam_y, zoom, wrap_x=False):
    R, C = len(terrain), len(terrain[0])
    screen_w, screen_h = surface.get_size()

    map_w = C * TILE_SIZE
    # visible rectangle in base coords
    left_base   = cam_x
    top_base    = cam_y
    right_base  = cam_x + screen_w / zoom
    bottom_base = cam_y + screen_h / zoom

    c0 = int(left_base // TILE_SIZE) - 1
    r0 = int(top_base  // TILE_SIZE) - 1
    c1 = int(right_base // TILE_SIZE) + 2
    r1 = int(bottom_base // TILE_SIZE) + 2

    # vertical clamp
    r0 = max(0, r0)
    r1 = min(R, r1)

    # horizontal: use offsets if wrapping; else clamp
    if wrap_x:
        x_offsets = visible_wrap_x_offsets(cam_x, zoom, screen_w, map_w, True)
    else:
        c0 = max(0, c0)
        c1 = min(C, c1)
        x_offsets = [0]

    # terrain
    for ox in x_offsets:
        for r in range(r0, r1):
            y = ((r * TILE_SIZE - cam_y)) * zoom
            h = TILE_SIZE * zoom
            iy, ih = int(y), int(h) + 1
            for c in range(c0, c1):
                cc = (c % C) if wrap_x else c
                base_col = TERRAIN_COLOURS.get(terrain[r][cc], (0, 0, 0))
                x = ((c * TILE_SIZE - cam_x) + ox) * zoom
                w = TILE_SIZE * zoom
                pygame.draw.rect(surface, base_col, pygame.Rect(int(x), iy, int(w)+1, ih))

    # owner overlay
    overlay.fill((0, 0, 0, 0))
    for ox in x_offsets:
        for r in range(r0, r1):
            y = ((r * TILE_SIZE - cam_y)) * zoom
            h = TILE_SIZE * zoom
            iy, ih = int(y), int(h) + 1
            for c in range(c0, c1):
                cc = (c % C) if wrap_x else c
                pid = owner[r][cc]
                if pid == 0:
                    continue
                col_rgb = OWNER_COLOURS.get(pid)
                if not col_rgb:
                    continue
                is_water = terrain[r][cc] in WATER_TERRAINS
                a = OWNER_ALPHA_WATER if is_water else OWNER_ALPHA_LAND
                if a <= 0:
                    continue
                x = ((c * TILE_SIZE - cam_x) + ox) * zoom
                w = TILE_SIZE * zoom
                pygame.draw.rect(
                    overlay,
                    (col_rgb[0], col_rgb[1], col_rgb[2], a),
                    pygame.Rect(int(x), iy, int(w)+1, ih)
                )
    surface.blit(overlay, (0, 0))

# ---- Exit button helpers ----
def exit_btn_rect(screen_w, screen_h):
    return pygame.Rect(
        screen_w - X_BTN_PADDING - X_BTN_SIZE,
        X_BTN_PADDING,
        X_BTN_SIZE,
        X_BTN_SIZE
    )

def draw_exit_button(surface):
    r = exit_btn_rect(*surface.get_size())
    pygame.draw.rect(surface, (35, 35, 35), r, border_radius=6)
    pygame.draw.rect(surface, (90, 90, 90), r, width=2, border_radius=6)
    pad = 7
    pygame.draw.line(surface, (220, 220, 220),
                     (r.left + pad, r.top + pad), (r.right - pad, r.bottom - pad), width=2)
    pygame.draw.line(surface, (220, 220, 220),
                     (r.left + pad, r.bottom - pad), (r.right - pad, r.top + pad), width=2)
