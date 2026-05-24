"""
ant.py — Ant class for Ant Colony Simulation

Each ant is an autonomous agent with two states:
  SEARCHING  — wanders semi-randomly, biased toward existing pheromone trails
  RETURNING  — retraces its exact path back to the nest, depositing pheromone

The emergent colony behaviour (shortest-path discovery) arises entirely
from many ants following these two simple rules simultaneously.
"""

import random


class Ant:
    """
    Individual ant agent.

    State machine:
        SEARCHING  Moves one cell per step, choosing among neighbours
                   weighted by pheromone intensity. Records every cell
                   visited in self.path.

        RETURNING  Pops cells from self.path in reverse, depositing pheromone
                   at each step. Switches back to SEARCHING once the nest
                   is reached.

    Attributes:
        x, y          (int):  Current grid cell.
        state         (str):  SEARCHING or RETURNING.
        path          (list): Ordered cells visited this search trip.
        food_delivered (int): Lifetime food units brought home (for stats).
    """

    SEARCHING = "searching"
    RETURNING = "returning"

    # Pheromone deposit scaling constant (deposit = DEPOSIT_STRENGTH / path_length)
    DEPOSIT_STRENGTH = 20.0

    # Ants that wander longer than this without finding food reset to the nest
    MAX_PATH_LENGTH = 350

    # How strongly pheromone trails bias movement vs pure randomness
    # Higher = ants converge on trails faster;  lower = more exploration
    PHEROMONE_WEIGHT = 4.0

    def __init__(self, nest_x, nest_y):
        """
        Initialise an ant at the nest in SEARCHING state.

        Args:
            nest_x (int): Nest column.
            nest_y (int): Nest row.
        """
        self.nest_x        = nest_x
        self.nest_y        = nest_y
        self.x             = nest_x
        self.y             = nest_y
        self.state         = self.SEARCHING
        self.path          = []   # cells visited this trip, in order
        self.food_delivered = 0   # lifetime deliveries

    # ── main update (called every simulation step) ────────────────────────

    def update(self, world):
        """
        Advance this ant by one step.

        Args:
            world (World): Simulation environment for pheromone/food queries.
        """
        if self.state == self.SEARCHING:
            self._search_step(world)
        else:
            self._return_step(world)

    # ── state behaviour ───────────────────────────────────────────────────

    def _search_step(self, world):
        """
        Move one cell while searching for food.

        Algorithm:
          1. Check current cell for food — switch to RETURNING if found.
          2. Reset if path has grown too long (ant is lost).
          3. Record current cell in path.
          4. Build weighted candidate neighbours:
               weight = 0.1 + pheromone_value * PHEROMONE_WEIGHT
             Previous cell excluded to prevent immediate backtracking.
          5. Pick next cell via weighted random selection.
        """
        # 1. food check
        food = world.get_food_at(self.x, self.y)
        if food:
            food.collect(1)
            self.state = self.RETURNING
            return

        # 2. lost-ant reset
        if len(self.path) >= self.MAX_PATH_LENGTH:
            self._reset()
            return

        # 3. record position
        self.path.append((self.x, self.y))

        # 4. weighted candidates (no backtrack)
        previous   = self.path[-2] if len(self.path) >= 2 else None
        neighbours = world.get_neighbours(self.x, self.y)
        candidates = [(nx, ny) for nx, ny in neighbours if (nx, ny) != previous]
        if not candidates:
            candidates = neighbours

        weights = [
            0.1 + world.get_pheromone(nx, ny) * self.PHEROMONE_WEIGHT
            for nx, ny in candidates
        ]

        # 5. move
        self.x, self.y = random.choices(candidates, weights=weights, k=1)[0]

    def _return_step(self, world):
        """
        Move one cell back toward the nest along the recorded path.
        Deposits pheromone at current cell before each step.

        Deposit strength scales inversely with path length:
            deposit = DEPOSIT_STRENGTH / path_length

        Shorter paths produce stronger deposits per cell, so they
        become the dominant trail over time. This is the core ACO
        rule that drives shortest-path convergence.
        """
        # Shorter path → stronger deposit (clamped to a safe range)
        deposit = max(0.05, min(0.5, 20.0 / (len(self.path) + 1)))
        world.deposit(self.x, self.y, deposit)

        if not self.path:
            self.food_delivered += 1
            self._reset()
            return

        self.x, self.y = self.path.pop()

    # ── drawing ───────────────────────────────────────────────────────────

    def draw(self, surface, cell_size, pygame):
        """
        Draw the ant as a small filled circle centred on its cell.

        Yellow = carrying food (RETURNING).
        Grey   = searching (SEARCHING).

        Args:
            surface   (pygame.Surface): Target surface.
            cell_size (int):            Pixels per grid cell.
            pygame:                     Pygame module reference.
        """
        cx = self.x * cell_size + cell_size // 2
        cy = self.y * cell_size + cell_size // 2

        if self.state == self.RETURNING:
            colour, radius = (255, 215, 50), 3
        else:
            colour, radius = (210, 210, 220), 2

        pygame.draw.circle(surface, colour, (cx, cy), radius)

    # ── helpers ───────────────────────────────────────────────────────────

    def _reset(self):
        """Return ant to the nest and restart its search."""
        self.x     = self.nest_x
        self.y     = self.nest_y
        self.state = self.SEARCHING
        self.path.clear()

    @property
    def is_carrying(self):
        """True when the ant has food and is heading back to the nest."""
        return self.state == self.RETURNING

    def __repr__(self):
        return (
            f"Ant(pos=({self.x},{self.y}), state={self.state}, "
            f"path={len(self.path)}, delivered={self.food_delivered})"
        )
