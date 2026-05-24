"""
food.py — Food class for Ant Colony Simulation

Represents a single food source on the grid.
Tracks remaining quantity and provides a collect() interface for ants.
"""


class Food:
    """
    A food source placed at a fixed cell on the grid.

    Attributes:
        x               (int):   Cell column of this food source.
        y               (int):   Cell row of this food source.
        quantity        (int):   Remaining food units.
        initial_quantity(int):   Starting quantity (used to compute ratio).
    """

    def __init__(self, x, y, quantity):
        """
        Initialise a food source.

        Args:
            x        (int): Grid column position.
            y        (int): Grid row position.
            quantity (int): Starting food units (must be > 0).
        """
        self.x                = x
        self.y                = y
        self.quantity         = quantity
        self.initial_quantity = quantity

    # ── public interface ──────────────────────────────────────────────────

    @property
    def is_depleted(self):
        """True when all food units have been collected."""
        return self.quantity <= 0

    @property
    def ratio(self):
        """
        Fraction of food remaining as a float in [0.0, 1.0].
        1.0 = full,  0.0 = completely depleted.
        Used by the renderer to fade the colour as food runs out.
        """
        if self.initial_quantity <= 0:
            return 0.0
        return self.quantity / self.initial_quantity

    def collect(self, amount=1):
        """
        Remove up to `amount` units from this source.

        Args:
            amount (int): Units to collect (default 1 per ant visit).

        Returns:
            int: Actual units taken (may be less than amount near depletion).
        """
        taken = min(amount, self.quantity)
        self.quantity -= taken
        return taken

    def __repr__(self):
        return (f"Food(x={self.x}, y={self.y}, "
                f"qty={self.quantity}/{self.initial_quantity})")
