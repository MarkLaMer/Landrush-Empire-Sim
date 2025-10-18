import heapq
from config import TERRAIN_COST, ATTACK_EXTRA, NEI4, INF

def in_bounds(R, C, r, c):
    return 0 <= r < R and 0 <= c < C

class Player:
    """
    Simple terrain-speed-aware fill using integer ticks.
    Min-heap of (eta_tick, r, c).
    """
    def __init__(self, wrap_x=False):
        self.fills = []
        self.tick = 0
        self.wrap_x = wrap_x

    def start_expand(self, terrain, owner, start, color_id):
        R, C = len(owner), len(owner[0])
        sr, sc = start
        if not in_bounds(R, C, sr, sc):
            return
        # must be passable
        if TERRAIN_COST.get(terrain[sr][sc], INF) >= INF:
            return
        # claim start immediately (even if owned)
        owner[sr][sc] = color_id

        heap = []
        scheduled = set()

        # seed neighbours
        for dr, dc in NEI4:
            nr, nc = sr + dr, sc + dc
            if self.wrap_x:
                nc %= C
            if not (0 <= nr < R):
                continue
            if (nr, nc) in scheduled:
                continue

            base = TERRAIN_COST.get(terrain[nr][nc], INF)
            if base < INF:
                extra = ATTACK_EXTRA if (owner[nr][nc] != 0 and owner[nr][nc] != color_id) else 0
                eta = self.tick + base + extra
                heapq.heappush(heap, (eta, nr, nc))
                scheduled.add((nr, nc))

        self.fills.append({"color": color_id, "heap": heap, "scheduled": scheduled, "done": False})

    def step(self, terrain, owner, max_claims_per_fill=10):
        """Advance one tick."""
        self.tick += 1
        R, C = len(owner), len(owner[0])
        to_remove = []

        for i, f in enumerate(self.fills):
            if f["done"]:
                to_remove.append(i)
                continue
            color = f["color"]
            heap = f["heap"]
            scheduled = f["scheduled"]

            claims = 0
            while heap and heap[0][0] <= self.tick and claims < max_claims_per_fill:
                _, r, c = heapq.heappop(heap)
                owner[r][c] = color
                claims += 1

                # schedule neighbours
                for dr, dc in NEI4:
                    nr, nc = r + dr, c + dc
                    if self.wrap_x:
                        nc %= C
                    if not (0 <= nr < R):
                        continue
                    if (nr, nc) in scheduled:
                        continue

                    cost = TERRAIN_COST.get(terrain[nr][nc], INF)
                    if cost < INF:
                        extra = ATTACK_EXTRA if (owner[nr][nc] != 0 and owner[nr][nc] != color) else 0
                        eta = self.tick + cost + extra
                        heapq.heappush(heap, (eta, nr, nc))
                        scheduled.add((nr, nc))

            if not heap:
                f["done"] = True
                to_remove.append(i)

        for idx in reversed(to_remove):
            self.fills.pop(idx)
