from config import TILE_SIZE

def wrap_col(c, C):
    return c % C

def clamp_camera(cam_x, cam_y, zoom, screen_w, screen_h, map_w_px, map_h_px, wrap_x=False):
    """
    cam_x, cam_y are in base map pixels (TILE_SIZE space), not scaled.
    Horizontal can wrap; vertical clamps.
    """
    # X
    if wrap_x and map_w_px > 0:
        cam_x %= map_w_px
    else:
        view_w_base = screen_w / zoom
        max_x = max(0, map_w_px - view_w_base)
        cam_x = max(0, min(cam_x, max_x))

    # Y (always clamp)
    view_h_base = screen_h / zoom
    max_y = max(0, map_h_px - view_h_base)
    cam_y = max(0, min(cam_y, max_y))
    return cam_x, cam_y

def screen_to_cell(mx, my, cam_x, cam_y, zoom, rows, cols, wrap_x=False):
    """Convert screen pixel -> (row, col) tile using camera & zoom."""
    map_x_base = cam_x + mx / zoom
    map_y_base = cam_y + my / zoom
    c = int(map_x_base // TILE_SIZE)
    r = int(map_y_base // TILE_SIZE)
    if wrap_x:
        c %= cols
    r = max(0, min(rows - 1, r))  # vertical clamp
    return r, c

def visible_wrap_x_offsets(cam_x, zoom, screen_w, map_w, wrap_x):
    """
    Return the minimal list of horizontal base-pixel offsets needed on screen.
    Only 1 or 2 copies horizontally are ever necessary.
    """
    if not wrap_x:
        return [0]
    left   = cam_x
    right  = cam_x + screen_w / zoom
    offsets = [0]
    if left < 0:
        offsets.append(-map_w)
    if right > map_w:
        offsets.append(map_w)
    # dedupe
    return list(dict.fromkeys(offsets))
