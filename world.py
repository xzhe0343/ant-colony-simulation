"""
world.py — World class for Ant Colony Simulation

Owns the pheromone grid, food sources, and obstacle cells.
Updated every frame: pheromones evaporate, food tracks depletion.
Handles drawing all three layers to the Pygame surface.
"""

import pygame
from food import Food


# ── Colours ───────────────────────────────────────────────────────────────
FOOD_FULL     = (60,  200, 90)
FOOD_BORDER   = (20,  80,  30)
FOOD_DEPLETED = (40,  40,  40)
OBSTACLE_COL  = (55,  55,  65)    # dark slate — obstacle cells
OBSTACLE_EDGE = (35,  35,  45)    # slightly darker border


class World:
    """
    The simulation environment.

    Responsibilities:
      - 2D grid of pheromone intensities (floats 0.0–1.0), evaporated each frame.
      - Food objects for ant interaction.
      - Obstacle set: cells ants cannot enter.
      - Drawing all three layers to a Pygame surface.

    Attributes:
        width        (int):         Grid width in cells.
        height       (int):         Grid height in cells.
        cell_size    (int):         Pixel size of each cell.
        pheromones   (list[list]):  2D float grid [0.0, 1.0].
        food_sources (list[Food]):  All food objects on the map.
        obstacles    (set):         Set of (x, y) tuples that are impassable.
    """

    _DECAY_FLOOR = 0.002

    def __init__(self, config):
        """
        Build the world from a loaded Config object.

        Args:
            config (Config): Validated simulation settings.
        """
        self.width     = config.grid_width
        self.height    = config.grid_height
        self.cell_size = config.cell_size
        self._evap     = config.evaporation_rate

        # Pheromone grid — indexed pheromones[y][x]
        self.pheromones = [
            [0.0] * self.width for _ in range(self.height)
        ]

        # Food objects
        self.food_sources = [
            Food(x, y, qty) for x, y, qty in config.food_sources
        ]

        # Obstacle set — expand rectangles to individual cells
        self.obstacles = set()
        for x1, y1, x2, y2 in config.obstacles:
            for ox in range(x1, x2 + 1):
                for oy in range(y1, y2 + 1):
                    if self._in_bounds(ox, oy):
                        self.obstacles.add((ox, oy))

    # ── update ────────────────────────────────────────────────────────────

    def update(self):
        """
        Decay all pheromones by the evaporation rate each frame.
        Values below _DECAY_FLOOR are snapped to 0.0 to avoid float drift.
        """
        factor = 1.0 - self._evap
        for y in range(self.height):
            for x in range(self.width):
                v = self.pheromones[y][x]
                if v > 0.0:
                    v *= factor
                    self.pheromones[y][x] = v if v >= self._DECAY_FLOOR else 0.0

    # ── pheromone interface ───────────────────────────────────────────────

    def deposit(self, x, y, amount):
        """Add pheromone at (x, y), clamped to 1.0. Skips obstacle cells."""
        if self._in_bounds(x, y) and (x, y) not in self.obstacles:
            self.pheromones[y][x] = min(1.0, self.pheromones[y][x] + amount)

    def get_pheromone(self, x, y):
        """Return pheromone intensity at (x, y), or 0.0 if out of bounds."""
        if self._in_bounds(x, y):
            return self.pheromones[y][x]
        return 0.0

    def get_neighbours(self, x, y):
        """
        Return valid passable neighbours of (x, y), including diagonals.
        Obstacle cells and out-of-bounds cells are excluded.

        Returns:
            list[tuple[int, int]]: Passable adjacent cells.
        """
        neighbours = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if self._in_bounds(nx, ny) and (nx, ny) not in self.obstacles:
                    neighbours.append((nx, ny))
        return neighbours

    # ── food interface ────────────────────────────────────────────────────

    def get_food_at(self, x, y):
        """
        Return the Food whose 2x2 footprint covers cell (x, y), or None.
        Food renders as a 2x2 block anchored at (food.x, food.y), so all
        four cells in that block trigger collection.
        """
        for food in self.food_sources:
            if not food.is_depleted:
                if food.x <= x <= food.x + 1 and food.y <= y <= food.y + 1:
                    return food
        return None

    @property
    def active_food_count(self):
        """Number of food sources that still have units remaining."""
        return sum(1 for f in self.food_sources if not f.is_depleted)

    # ── drawing ───────────────────────────────────────────────────────────

    def draw(self, surface):
        """
        Render obstacles, pheromone trails, and food sources in that order.

        Args:
            surface (pygame.Surface): Window surface to draw onto.
        """
        self._draw_obstacles(surface)
        self._draw_pheromones(surface)
        self._draw_food(surface)

    def _draw_obstacles(self, surface):
        """Draw obstacle cells as solid dark rectangles."""
        cs = self.cell_size
        for ox, oy in self.obstacles:
            rect = pygame.Rect(ox * cs, oy * cs, cs, cs)
            pygame.draw.rect(surface, OBSTACLE_COL, rect)
            pygame.draw.rect(surface, OBSTACLE_EDGE, rect, 1)  # 1px border

    def _draw_pheromones(self, surface):
        """Draw non-zero pheromone cells as blue-white coloured squares."""
        cs = self.cell_size
        for y in range(self.height):
            for x in range(self.width):
                v = self.pheromones[y][x]
                if v >= self._DECAY_FLOOR:
                    iv = int(v * 255)
                    colour = (iv // 2, iv, min(255, iv + 80))
                    pygame.draw.rect(surface, colour,
                                     pygame.Rect(x * cs, y * cs, cs, cs))

    def _draw_food(self, surface):
        """
        Draw food sources as coloured squares.
        Colour fades from bright green to grey as food depletes.
        """
        cs   = self.cell_size
        size = cs * 2

        for food in self.food_sources:
            px, py = food.x * cs, food.y * cs
            if food.is_depleted:
                inner = pygame.Rect(px + cs // 4, py + cs // 4,
                                    cs + cs // 2, cs + cs // 2)
                pygame.draw.rect(surface, FOOD_DEPLETED, inner)
            else:
                r = food.ratio
                colour = (int(40 + (1-r)*80), int(80 + r*120), int(30 + (1-r)*40))
                border = (max(0,colour[0]-40), max(0,colour[1]-120), max(0,colour[2]-20))
                inner = pygame.Rect(px, py, size, size)
                pygame.draw.rect(surface, border,  inner.inflate(4, 4))
                pygame.draw.rect(surface, colour,  inner)

    # ── helpers ───────────────────────────────────────────────────────────

    def _in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def is_obstacle(self, x, y):
        """Return True if cell (x, y) is an obstacle."""
        return (x, y) in self.obstacles

    def __repr__(self):
        return (f"World({self.width}x{self.height}, "
                f"food={len(self.food_sources)}, "
                f"obstacles={len(self.obstacles)})")
