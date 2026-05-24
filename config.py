"""
config.py — Config class for Ant Colony Simulation

Reads simulation settings from a plain-text config file.
Uses regular expressions to parse and validate every value.

Supported keys:
    grid_width, grid_height, cell_size, ant_count,
    evaporation_rate, nest_x, nest_y, fps,
    food      = x,y,quantity
    obstacle  = x1,y1,x2,y2   (filled rectangle of blocked cells)
"""

import re


class Config:
    """
    Parses and validates the simulation config file.

    Attributes:
        grid_width       (int):   Number of cells horizontally.
        grid_height      (int):   Number of cells vertically.
        cell_size        (int):   Pixel size of each cell.
        ant_count        (int):   Number of ants spawned at start.
        evaporation_rate (float): Pheromone decay per frame (0–1).
        nest_x           (int):   Nest column index.
        nest_y           (int):   Nest row index.
        fps              (int):   Target frames per second.
        food_sources     (list):  List of (x, y, quantity) tuples.
        obstacles        (list):  List of (x1, y1, x2, y2) rectangles.
    """

    _REQUIRED = {
        "grid_width", "grid_height", "cell_size",
        "ant_count", "evaporation_rate", "nest_x", "nest_y",
    }

    _DEFAULTS = {"fps": 60}

    # ── regex patterns ────────────────────────────────────────────────────
    _KV_LINE       = re.compile(r"^\s*(\w+)\s*=\s*(.+?)\s*$")
    _INT_VALUE     = re.compile(r"^\d+$")
    _FLOAT_VALUE   = re.compile(r"^\d+(\.\d+)?$")
    _FOOD_ENTRY    = re.compile(r"^\d+,\d+,\d+$")          # x,y,quantity
    _OBSTACLE_RECT = re.compile(r"^\d+,\d+,\d+,\d+$")      # x1,y1,x2,y2

    _INT_KEYS   = {"grid_width", "grid_height", "cell_size",
                   "ant_count", "nest_x", "nest_y", "fps"}
    _FLOAT_KEYS = {"evaporation_rate"}

    def __init__(self, filepath="config.txt"):
        """
        Load and validate config from the given file path.

        Args:
            filepath (str): Path to the config file.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError:        If any value is missing or invalid.
        """
        self.filepath     = filepath
        self.food_sources = []
        self.obstacles    = []   # list of (x1, y1, x2, y2) rectangles
        self._found_keys  = set()
        self._load()

    # ── public properties ─────────────────────────────────────────────────

    @property
    def window_width(self):
        """Pixel width of the simulation grid area."""
        return self.grid_width * self.cell_size

    @property
    def window_height(self):
        """Total pixel height: grid area + 50 px stats bar."""
        return self.grid_height * self.cell_size + 50

    # ── private: load ─────────────────────────────────────────────────────

    def _load(self):
        """Open the file, iterate lines, dispatch to helpers."""
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Config file not found: '{self.filepath}'. "
                "Make sure the file exists in the project folder."
            )

        for line_num, raw_line in enumerate(lines, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue

            match = self._KV_LINE.match(line)
            if not match:
                raise ValueError(
                    f"Line {line_num}: unrecognised format -> '{line}'\n"
                    "Expected:  key = value"
                )

            key   = match.group(1).lower()
            value = match.group(2).strip()

            if key == "food":
                self.food_sources.append(self._parse_food(value, line_num))
            elif key == "obstacle":
                self.obstacles.append(self._parse_obstacle(value, line_num))
            else:
                self._parse_setting(key, value, line_num)
                self._found_keys.add(key)

        self._apply_defaults()
        self._check_required()
        self._validate_ranges()

    def _parse_setting(self, key, raw, line_num):
        """Convert raw string to int or float and attach to self."""
        if key in self._INT_KEYS:
            if not self._INT_VALUE.match(raw):
                raise ValueError(
                    f"Line {line_num}: '{key}' must be a whole number, got '{raw}'"
                )
            setattr(self, key, int(raw))
        elif key in self._FLOAT_KEYS:
            if not self._FLOAT_VALUE.match(raw):
                raise ValueError(
                    f"Line {line_num}: '{key}' must be a decimal number, got '{raw}'"
                )
            setattr(self, key, float(raw))
        else:
            print(f"[Config] Warning: unknown key '{key}' on line {line_num} — skipped.")

    def _parse_food(self, raw, line_num):
        """
        Parse a food entry into a (x, y, quantity) tuple.
        Expected format: x,y,quantity  (three comma-separated integers)
        """
        if not self._FOOD_ENTRY.match(raw):
            raise ValueError(
                f"Line {line_num}: food must be 'x,y,quantity' — got '{raw}'"
            )
        x, y, qty = map(int, raw.split(","))
        return (x, y, qty)

    def _parse_obstacle(self, raw, line_num):
        """
        Parse an obstacle rectangle into a (x1, y1, x2, y2) tuple.
        Expected format: x1,y1,x2,y2  (four comma-separated integers)
        The rectangle is filled: all cells from (x1,y1) to (x2,y2) inclusive.
        """
        if not self._OBSTACLE_RECT.match(raw):
            raise ValueError(
                f"Line {line_num}: obstacle must be 'x1,y1,x2,y2' — got '{raw}'"
            )
        x1, y1, x2, y2 = map(int, raw.split(","))
        if x1 > x2 or y1 > y2:
            raise ValueError(
                f"Line {line_num}: obstacle x1 <= x2 and y1 <= y2 required, "
                f"got ({x1},{y1}) to ({x2},{y2})"
            )
        return (x1, y1, x2, y2)

    def _apply_defaults(self):
        """Fill in optional keys not present in the file."""
        for key, value in self._DEFAULTS.items():
            if key not in self._found_keys:
                setattr(self, key, value)
                self._found_keys.add(key)

    def _check_required(self):
        """Raise ValueError if any required key is missing."""
        missing = self._REQUIRED - self._found_keys
        if missing:
            raise ValueError(
                f"Config is missing required key(s): {', '.join(sorted(missing))}"
            )

    def _validate_ranges(self):
        """Sanity-check values before the simulation starts."""
        if not (1 <= self.ant_count <= 1000):
            raise ValueError(f"ant_count must be 1–1000, got {self.ant_count}")
        if not (0.0 < self.evaporation_rate < 1.0):
            raise ValueError(
                f"evaporation_rate must be between 0.0 and 1.0, "
                f"got {self.evaporation_rate}"
            )
        if not (1 <= self.cell_size <= 50):
            raise ValueError(f"cell_size must be 1–50 px, got {self.cell_size}")
        if not (0 <= self.nest_x < self.grid_width):
            raise ValueError(
                f"nest_x={self.nest_x} out of grid (0–{self.grid_width-1})"
            )
        if not (0 <= self.nest_y < self.grid_height):
            raise ValueError(
                f"nest_y={self.nest_y} out of grid (0–{self.grid_height-1})"
            )
        for i, (fx, fy, qty) in enumerate(self.food_sources, 1):
            if not (0 <= fx < self.grid_width):
                raise ValueError(f"Food {i}: x={fx} out of grid")
            if not (0 <= fy < self.grid_height):
                raise ValueError(f"Food {i}: y={fy} out of grid")
            if qty <= 0:
                raise ValueError(f"Food {i}: quantity must be > 0, got {qty}")

    def __repr__(self):
        return (
            f"Config(grid={self.grid_width}x{self.grid_height}, "
            f"cell={self.cell_size}px, ants={self.ant_count}, "
            f"evap={self.evaporation_rate}, "
            f"food={len(self.food_sources)}, "
            f"obstacles={len(self.obstacles)})"
        )
