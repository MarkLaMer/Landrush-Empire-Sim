# ---- Basic config (trimmed) ----

TILE_SIZE = 8  # base tile size in map pixels (do NOT change at runtime)

# Terrain render colors (base map)
TERRAIN_COLOURS = {
    'P': (195, 236, 178),  # Plain
    'D': (255, 242, 175),  # Desert
    'W': (28, 64, 138),    # Water
    'M': (87, 79, 71),     # Mountain
    'F': (18, 66, 26),     # Forest
    'S': (89, 70, 24),     # Shrub
    'R': (170, 218, 255),  # River
    'I': (232, 232, 232),  # Ice
}

# Player overlay colours
OWNER_COLOURS = {
    0: None,               # unclaimed -> draw terrain colour
    2: (0, 255, 0),        # Player 1
    3: (255, 165, 0),      # Player 2
    4: (135, 206, 235),    # Player 3
}

# Owner overlay opacity (0–255). Lower = more transparent.
OWNER_ALPHA_LAND  = 140
OWNER_ALPHA_WATER = 40
WATER_TERRAINS = {'W'}

# Terrain costs (integer ticks). INF = impassable. Lower = faster spread.
INF = 10**9
TERRAIN_COST = {
    'P': 1,   # fast (was 0.2)
    'R': 1,
    'S': 20,
    'F': 24,
    'W': 28,
    'M': 46,
    'D': 50,
    'I': 50,
}
ATTACK_EXTRA = 10  # extra ticks for taking an enemy tile

# 4-neighbour moves
NEI4 = [(1,0), (-1,0), (0,1), (0,-1)]

# Wrapping mode (horizontal globe-like wrap). Set True if you want always-on.
WRAP_X_DEFAULT = False

# UI
X_BTN_SIZE = 28
X_BTN_PADDING = 8

# Camera defaults
START_ZOOM = 1.5
MIN_ZOOM = 0.25
MAX_ZOOM = 6.0
PAN_SPEED = 700.0  # base pixels/sec (independent of zoom)
