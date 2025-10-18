import os
import pygame
from terrain import load_terrain_txt
from config import TILE_SIZE, TERRAIN_COLOURS

MAPS_DIR = "maps"          # where your .txt maps live
BLUR_STRENGTH = 0.10       # ~10% blur (feel free to tweak to 0.05–0.2)

def _friendly_name(fname: str) -> str:
    """middle_earth.txt -> Middle Earth"""
    base = os.path.splitext(os.path.basename(fname))[0]
    return base.replace("_", " ").title()

def _make_preview_surface(terrain, size_px):
    """
    Build a full-map preview scaled to window, slightly blurred.
    Fast path: draw 1px-per-tile then smoothscale.
    """
    rows, cols = len(terrain), len(terrain[0])

    # tiny base surface, 1x1 per tile
    base = pygame.Surface((cols, rows))
    lock = base.lock() if hasattr(base, "lock") else None
    for r in range(rows):
        for c in range(cols):
            color = TERRAIN_COLOURS.get(terrain[r][c], (0, 0, 0))
            base.set_at((c, r), color)
    if lock: base.unlock()

    # scale to window size
    preview = pygame.transform.smoothscale(base, size_px)

    # gentle blur via downscale->upscale (two-pass “cheap blur”)
    if BLUR_STRENGTH > 0:
        w, h = size_px
        down_w = max(1, int(w * (1.0 - BLUR_STRENGTH)))
        down_h = max(1, int(h * (1.0 - BLUR_STRENGTH)))
        small = pygame.transform.smoothscale(preview, (down_w, down_h))
        preview = pygame.transform.smoothscale(small, (w, h))

    return preview

def run_menu(screen) -> str | None:
    """
    Returns the full path to the selected map (or None if cancelled).
    UI:
      - Left: list of maps (click to select)
      - Right: live preview (full map fit) with slight blur
      - Bottom: Start button (enabled when a map is selected)
      - ESC or click X closes with None
      - ENTER starts if a map is selected
    """
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 24)
    big  = pygame.font.SysFont(None, 36)

    # discover maps
    maps = []
    if os.path.isdir(MAPS_DIR):
        for fname in sorted(os.listdir(MAPS_DIR)):
            if fname.lower().endswith(".txt"):
                path = os.path.join(MAPS_DIR, fname)
                maps.append(( _friendly_name(fname), path ))
    else:
        maps = []

    selected_idx = 0 if maps else -1
    preview_cache: dict[str, pygame.Surface] = {}

    def get_preview(path: str, target_size):
        key = (path, target_size)
        if key in preview_cache:
            return preview_cache[key]
        try:
            terrain = load_terrain_txt(path)
            surf = _make_preview_surface(terrain, target_size)
        except Exception:
            # fallback if file busted
            surf = pygame.Surface(target_size)
            surf.fill((30, 30, 30))
        preview_cache[key] = surf
        return surf

    running = True
    while running:
        screen_w, screen_h = screen.get_size()
        clock.tick(60)

        # layout
        sidebar_w = max(260, int(screen_w * 0.28))
        list_top  = 80
        list_pad  = 10
        item_h    = 36

        right_x   = sidebar_w + 20
        right_w   = max(100, screen_w - right_x - 20)
        right_h   = max(100, screen_h - 100)

        # buttons
        start_rect = pygame.Rect(
            screen_w//2 - 80, screen_h - 60, 160, 40
        )

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and selected_idx >= 0:
                    return maps[selected_idx][1]
                # list navigation
                if maps:
                    if event.key == pygame.K_UP:
                        selected_idx = (selected_idx - 1) % len(maps)
                    elif event.key == pygame.K_DOWN:
                        selected_idx = (selected_idx + 1) % len(maps)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                # click list
                if mx < sidebar_w:
                    # figure which item
                    idx = (my - list_top) // (item_h + list_pad)
                    if 0 <= idx < len(maps):
                        selected_idx = idx
                # click start
                if start_rect.collidepoint(event.pos) and selected_idx >= 0:
                    return maps[selected_idx][1]

        # draw bg
        screen.fill((12, 12, 12))

        # title
        title = big.render("Select a Map", True, (240, 240, 240))
        screen.blit(title, (20, 20))

        # left panel (list)
        pygame.draw.rect(screen, (22,22,22), (0, 60, sidebar_w, screen_h-60))
        for i, (label, path) in enumerate(maps):
            y = list_top + i * (item_h + list_pad)
            rect = pygame.Rect(12, y, sidebar_w - 24, item_h)
            if i == selected_idx:
                pygame.draw.rect(screen, (60, 60, 80), rect, border_radius=6)
            else:
                pygame.draw.rect(screen, (35, 35, 35), rect, border_radius=6)
            txt = font.render(label, True, (235, 235, 235))
            screen.blit(txt, (rect.x + 10, rect.y + (item_h - txt.get_height())//2))

        # right panel (preview)
        pygame.draw.rect(screen, (18,18,18), (right_x-10, 60, right_w+20, right_h+20), border_radius=8)
        preview_area = pygame.Rect(right_x, 70, right_w, right_h)
        if selected_idx >= 0:
            _, sel_path = maps[selected_idx]
            preview = get_preview(sel_path, (preview_area.w, preview_area.h))
            screen.blit(preview, preview_area.topleft)
        else:
            placeholder = font.render("No maps found in /maps", True, (180, 180, 180))
            screen.blit(placeholder, (preview_area.x + 20, preview_area.y + 20))

        # Start button
        pygame.draw.rect(screen, (45,145,95) if selected_idx >= 0 else (60,60,60),
                         start_rect, border_radius=8)
        start_txt = font.render("Start", True, (0,0,0) if selected_idx >= 0 else (160,160,160))
        screen.blit(start_txt, (
            start_rect.centerx - start_txt.get_width()//2,
            start_rect.centery - start_txt.get_height()//2
        ))

        pygame.display.flip()

    return None
