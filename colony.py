"""
colony.py — Colony class for Ant Colony Simulation

Manages the entire ant population: spawning, updating every frame,
drawing, and tracking collective statistics.

Highlights:
  - count_carrying() is implemented recursively as a demonstration
    of recursion on a real data structure (required advanced topic).
  - Food delivery detection: compares ant state before/after update.
"""

import pygame
from ant import Ant


class Colony:
    """
    The ant colony — owns and coordinates all Ant instances.

    Attributes:
        nest_x, nest_y (int):  Nest position in grid cells.
        ants           (list): Every Ant object in the simulation.
        food_collected (int):  Total food units delivered to the nest so far.
    """

    def __init__(self, config):
        """
        Spawn all ants at the nest position defined in config.

        Args:
            config (Config): Validated simulation settings.
        """
        self.nest_x        = config.nest_x
        self.nest_y        = config.nest_y
        self.food_collected = 0

        # All ants start at the nest, state = SEARCHING
        self.ants = [
            Ant(config.nest_x, config.nest_y)
            for _ in range(config.ant_count)
        ]

    # ── update ────────────────────────────────────────────────────────────

    def update(self, world):
        """
        Advance every ant by one simulation step.

        Also detects food delivery: an ant that was RETURNING and is now
        SEARCHING has just deposited food at the nest.

        Args:
            world (World): Passed to each ant for environment interactions.
        """
        for ant in self.ants:
            was_carrying = ant.is_carrying
            ant.update(world)
            # Ant flipped from RETURNING → SEARCHING means it delivered food
            if was_carrying and not ant.is_carrying:
                self.food_collected += 1

    # ── statistics ────────────────────────────────────────────────────────

    def count_carrying(self, index=0):
        """
        Recursively count the number of ants currently carrying food.

        This uses recursion to traverse the ants list — an intentional
        demonstration of recursive thinking on a Python list.

        Base case:   index >= len(self.ants) → no more ants, return 0.
        Recursive:   1 (if current ant is carrying) + count_carrying(index+1).

        Args:
            index (int): Current position in self.ants. Default 0 = full list.

        Returns:
            int: Number of ants in RETURNING state.
        """
        if index >= len(self.ants):
            return 0
        this_ant = 1 if self.ants[index].is_carrying else 0
        return this_ant + self.count_carrying(index + 1)

    @property
    def searching_count(self):
        """Number of ants currently in SEARCHING state."""
        return len(self.ants) - self.count_carrying()

    # ── drawing ───────────────────────────────────────────────────────────

    def draw(self, surface, cell_size):
        """
        Draw every ant onto the surface.

        Delegates to each Ant's own draw method so colour and size
        logic stays encapsulated in the Ant class.

        Args:
            surface   (pygame.Surface): Window surface to draw onto.
            cell_size (int):            Pixel size of one grid cell.
        """
        for ant in self.ants:
            ant.draw(surface, cell_size, pygame)

    def __repr__(self):
        carrying = self.count_carrying()
        return (
            f"Colony(total={len(self.ants)}, "
            f"carrying={carrying}, "
            f"searching={self.searching_count}, "
            f"food_collected={self.food_collected})"
        )
