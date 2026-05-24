"""
main.py — Ant Colony Simulation entry point

Manages the start menu, map selection, and the main simulation loop.
All simulation logic lives in world.py, colony.py, ant.py, and food.py.

Controls (simulation):
    SPACE       Pause / resume
    UP / DOWN   Speed  x1  x2  x4  x8  x16
    H           Toggle help / legend overlay
    R           Return to map selection menu
    ESC         Quit
"""

import sys
import pygame
from config import Config
from world  import World
from colony import Colony


# ── Map registry ──────────────────────────────────────────────────────────
MAPS = [
    ("Default",   "config.txt",        "100 ants  |  4 food sources  |  standard"),
    ("Easy",      "maps/easy.txt",      " 50 ants  |  3 food sources  |  close range"),
    ("Swarm",     "maps/swarm.txt",     "200 ants  |  6 food sources  |  high density"),
    ("Obstacles", "maps/obstacle.txt",  "120 ants  |  4 food sources  |  walls"),
]

# ── Colour palette ────────────────────────────────────────────────────────
BG          = (15,  15,  20)
GRID_COL    = (28,  28,  38)
NEST_COL    = (220, 160,  40)
NEST_GLOW   = (80,  55,   10)
STATS_BG    = (10,  10,   15)
STATS_LINE  = (60,  120, 200)
TEXT        = (200, 200, 210)
ACCENT      = (100, 180, 255)
WARN        = (255, 160,  50)
DIM         = (90,   90, 100)
SEL_BG      = (30,   50,  80)
SEL_BORDER  = (80,  140, 220)
TITLE_COL   = (130, 200, 255)
OVERLAY_BG  = (10,  12,  20, 210)   # semi-transparent


# ═══════════════════════════════════════════════════════════════════════════
#  START MENU
# ═══════════════════════════════════════════════════════════════════════════

def run_menu(screen, clock):
    """
    Display the map-selection start menu and return the chosen config path.

    Navigation:
        UP / DOWN   Move selection highlight.
        ENTER       Launch the highlighted map.
        ESC         Quit the application.

    Args:
        screen (pygame.Surface): The display surface.
        clock  (pygame.time.Clock): Pygame clock for frame-rate limiting.

    Returns:
        str | None: Path to the selected config file, or None to quit.
    """
    W, H     = screen.get_size()
    selected = 0

    font_title = pygame.font.SysFont("monospace", 28, bold=True)
    font_item  = pygame.font.SysFont("monospace", 18)
    font_desc  = pygame.font.SysFont("monospace", 13)
    font_hint  = pygame.font.SysFont("monospace", 13)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                elif event.key == pygame.K_UP:
                    selected = (selected - 1) % len(MAPS)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(MAPS)
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    return MAPS[selected][1]

        screen.fill(BG)

        # Title block
        title = font_title.render("ANT COLONY SIMULATION", True, TITLE_COL)
        screen.blit(title, (W // 2 - title.get_width() // 2, 60))
        sub = font_desc.render(
            "Emergent shortest-path discovery via pheromone trails", True, DIM)
        screen.blit(sub, (W // 2 - sub.get_width() // 2, 98))
        pygame.draw.line(screen, STATS_LINE, (60, 125), (W - 60, 125), 1)

        # Map list heading
        label = font_hint.render("SELECT A MAP", True, DIM)
        screen.blit(label, (W // 2 - label.get_width() // 2, 148))

        box_w, box_h, gap = 480, 64, 12
        start_y = 178

        for i, (name, _, desc) in enumerate(MAPS):
            bx = W // 2 - box_w // 2
            by = start_y + i * (box_h + gap)

            if i == selected:
                pygame.draw.rect(screen, SEL_BG,
                                 pygame.Rect(bx, by, box_w, box_h), border_radius=6)
                pygame.draw.rect(screen, SEL_BORDER,
                                 pygame.Rect(bx, by, box_w, box_h), 2, border_radius=6)
                nc, dc = (255, 255, 255), ACCENT
            else:
                pygame.draw.rect(screen, (22, 22, 30),
                                 pygame.Rect(bx, by, box_w, box_h), border_radius=6)
                pygame.draw.rect(screen, (45, 45, 60),
                                 pygame.Rect(bx, by, box_w, box_h), 1, border_radius=6)
                nc, dc = TEXT, DIM

            screen.blit(font_item.render(name, True, nc), (bx + 20, by + 10))
            screen.blit(font_desc.render(desc, True, dc), (bx + 20, by + 38))

        # Bottom hints
        pygame.draw.line(screen, STATS_LINE, (60, H - 48), (W - 60, H - 48), 1)
        hints = font_hint.render(
            "UP / DOWN  select     ENTER  start     ESC  quit", True, DIM)
        screen.blit(hints, (W // 2 - hints.get_width() // 2, H - 30))

        pygame.display.flip()
        clock.tick(30)


# ═══════════════════════════════════════════════════════════════════════════
#  SIMULATION DRAWING HELPERS
# ═══════════════════════════════════════════════════════════════════════════

def draw_grid(surface, config):
    """Draw faint cell grid lines across the simulation area."""
    gh = config.grid_height * config.cell_size
    for x in range(0, config.window_width + 1, config.cell_size):
        pygame.draw.line(surface, GRID_COL, (x, 0), (x, gh))
    for y in range(0, gh + 1, config.cell_size):
        pygame.draw.line(surface, GRID_COL, (0, y), (config.window_width, y))


def draw_nest(surface, config):
    """Draw the colony nest as an amber glowing circle."""
    half = config.cell_size // 2
    cx   = config.nest_x * config.cell_size + half
    cy   = config.nest_y * config.cell_size + half
    r    = config.cell_size + half
    pygame.draw.circle(surface, NEST_GLOW, (cx, cy), r + 4)
    pygame.draw.circle(surface, NEST_COL,  (cx, cy), r)


def draw_stats_bar(surface, config, world, colony, font, clock, paused, speed):
    """
    Draw the bottom stats bar with live simulation counters.

    Displays FPS, speed multiplier, searching/carrying ant counts,
    total food delivered, active food source count, and control hints.
    """
    bar_y = config.grid_height * config.cell_size
    pygame.draw.rect(surface, STATS_BG,
                     pygame.Rect(0, bar_y, config.window_width, 50))
    pygame.draw.line(surface, STATS_LINE,
                     (0, bar_y), (config.window_width, bar_y), 1)

    stats = [
        (f"FPS:{int(clock.get_fps()):>3}",                           10,  TEXT),
        (f"x{speed}",                                                 80,  WARN),
        (f"Search:{colony.searching_count:>3}",                      130,  TEXT),
        (f"Carry:{colony.count_carrying():>3}",                      255,  TEXT),
        (f"Food:{colony.food_collected:>4}",                         370,  TEXT),
        (f"Src:{world.active_food_count}/{len(world.food_sources)}", 480,  TEXT),
    ]
    for text, x, col in stats:
        surface.blit(font.render(text, True, col), (x, bar_y + 17))

    hint = ("PAUSED  |  SPACE resume  R menu  H help  ESC quit"
            if paused else
            "SPACE pause  R menu  H help  ESC quit")
    label = font.render(hint, True, WARN if paused else DIM)
    surface.blit(label, (config.window_width - label.get_width() - 10, bar_y + 17))


def draw_help_overlay(surface, config, font_sm, font_lg):
    """
    Draw a semi-transparent legend overlay explaining the visual elements.

    Toggled by pressing H during the simulation. Useful during the
    presentation to orient the audience quickly.

    Args:
        surface  (pygame.Surface): Window surface to draw onto.
        config   (Config):         Used for positioning.
        font_sm  (pygame.Font):    Small font for legend items.
        font_lg  (pygame.Font):    Larger font for the overlay title.
    """
    W = config.window_width
    ow, oh = 310, 248
    ox = W - ow - 14
    oy = 14

    # Semi-transparent background panel
    panel = pygame.Surface((ow, oh), pygame.SRCALPHA)
    panel.fill(OVERLAY_BG)
    surface.blit(panel, (ox, oy))
    pygame.draw.rect(surface, STATS_LINE,
                     pygame.Rect(ox, oy, ow, oh), 1, border_radius=4)

    # Title
    title = font_lg.render("LEGEND", True, TITLE_COL)
    surface.blit(title, (ox + 14, oy + 12))
    pygame.draw.line(surface, STATS_LINE,
                     (ox + 10, oy + 34), (ox + ow - 10, oy + 34), 1)

    # Legend entries: (dot_colour, radius, label)
    entries = [
        (None,           0, "── Ants ──────────────────"),
        ((210, 210, 220), 4, "Searching for food"),
        ((255, 215,  50), 5, "Carrying food to nest"),
        (None,           0, "── Environment ───────────"),
        ((220, 160,  40), 7, "Nest (colony home)"),
        ((60,  200,  90), 0, "Food source (green square)"),
        ((55,   55,  65), 0, "Obstacle (impassable wall)"),
        (None,           0, "── Pheromone trail ────────"),
        ((40,   80, 170), 0, "Faint trail (old / weak)"),
        ((100, 200, 255), 0, "Bright trail (fresh / strong)"),
    ]

    cy = oy + 44
    for colour, radius, label in entries:
        lx = ox + 14

        if colour is None:
            # Section divider
            divider = font_sm.render(label, True, DIM)
            surface.blit(divider, (lx, cy))
        else:
            if radius > 0:
                pygame.draw.circle(surface, colour, (lx + 8, cy + 7), radius)
            else:
                pygame.draw.rect(surface, colour,
                                 pygame.Rect(lx + 2, cy + 2, 12, 12))
            text = font_sm.render(label, True, TEXT)
            surface.blit(text, (lx + 24, cy))

        cy += 20

    # Dismiss hint
    hint = font_sm.render("H  close", True, DIM)
    surface.blit(hint, (ox + ow - hint.get_width() - 12, oy + oh - 20))


# ═══════════════════════════════════════════════════════════════════════════
#  SIMULATION LOOP
# ═══════════════════════════════════════════════════════════════════════════

def run_simulation(screen, clock, config_path):
    """
    Load a map config and run the simulation until the user quits or returns.

    Args:
        screen      (pygame.Surface):    Display surface (may be resized).
        clock       (pygame.time.Clock): Frame-rate limiter.
        config_path (str):               Path to the map config file.

    Returns:
        bool: True  = go back to menu (R pressed).
              False = quit entirely (ESC / window close).
    """
    # ── load config ───────────────────────────────────────────────────────
    try:
        config = Config(config_path)
        print(f"[OK] Config  — {config}")
    except (FileNotFoundError, ValueError) as err:
        print(f"[ERROR] {err}")
        return True

    # ── resize window for this map ────────────────────────────────────────
    screen = pygame.display.set_mode((config.window_width, config.window_height))
    pygame.display.set_caption(f"Ant Colony Simulation — {config_path}")

    world  = World(config)
    colony = Colony(config)
    font   = pygame.font.SysFont("monospace", 14)
    font_sm = pygame.font.SysFont("monospace", 13)
    font_lg = pygame.font.SysFont("monospace", 15, bold=True)
    print(f"[OK] World   — {world}")
    print(f"[OK] Colony  — {colony}")
    print("[  ] SPACE pause  UP/DOWN speed  H help  R menu  ESC quit\n")

    paused       = False
    show_help    = False
    speed        = 1
    speed_levels = [1, 2, 4, 8, 16]

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_r:
                    return True
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_h:
                    show_help = not show_help
                elif event.key == pygame.K_UP:
                    idx     = speed_levels.index(speed)
                    # Cap at x8 when ant count >= 150 to protect frame rate
                    max_idx = 3 if config.ant_count >= 150 else len(speed_levels) - 1
                    speed   = speed_levels[min(idx + 1, max_idx)]
                elif event.key == pygame.K_DOWN:
                    idx   = speed_levels.index(speed)
                    speed = speed_levels[max(idx - 1, 0)]

        if not paused:
            for _ in range(speed):
                world.update()
                colony.update(world)

        screen.fill(BG)
        draw_grid(screen, config)
        world.draw(screen)
        colony.draw(screen, config.cell_size)
        draw_nest(screen, config)
        draw_stats_bar(screen, config, world, colony,
                       font, clock, paused, speed)

        if show_help:
            draw_help_overlay(screen, config, font_sm, font_lg)

        pygame.display.flip()
        clock.tick(config.fps)


# ═══════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════

def main():
    """
    Application entry point.

    Initialises Pygame and alternates between the start menu and
    simulation loop until the user exits.
    """
    pygame.init()
    screen = pygame.display.set_mode((800, 650))
    pygame.display.set_caption("Ant Colony Simulation")
    clock  = pygame.time.Clock()

    while True:
        config_path = run_menu(screen, clock)
        if config_path is None:
            break

        back_to_menu = run_simulation(screen, clock, config_path)
        if not back_to_menu:
            break

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
