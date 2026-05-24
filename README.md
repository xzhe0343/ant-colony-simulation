# Ant Colony Simulation
### COMP9001 Final Project

A real-time simulation of **emergent ant colony behaviour** built with Python and Pygame.

Hundreds of ants wander a grid following two simple rules — and from those rules alone, the colony collectively discovers the shortest path between the nest and every food source. No ant is "smart." The intelligence belongs to the colony.

---

## How to Run

**1. Install the only external dependency:**
```
pip install pygame
```

**2. Run the program:**
```
python main.py
```

A map selection menu will appear. Use arrow keys to pick a map and press Enter.

---

## Controls

| Key | Action |
|-----|--------|
| UP / DOWN | Navigate map menu / adjust simulation speed (x1 x2 x4 x8 x16) |
| ENTER | Start selected map |
| SPACE | Pause / resume simulation |
| H | Toggle legend overlay |
| R | Return to map selection menu |
| ESC | Quit |

---

## What You Are Watching

Each ant follows exactly two rules:

**Rule 1 — Searching:**
Wander semi-randomly. Cells with stronger pheromone trails are more likely to be chosen as the next step. Record every cell visited.

**Rule 2 — Returning:**
When food is found, retrace the exact recorded path back to the nest, depositing pheromone on every cell. Deposit strength is inversely proportional to path length.

Pheromone evaporates every frame. Shorter paths are completed faster, so they are reinforced more often before they fade. Over time the colony converges on the shortest routes — this is the **Ant Colony Optimisation (ACO) algorithm**, first described by Marco Dorigo in 1992.

---

## Maps

| Map | File | Description |
|-----|------|-------------|
| Default | config.txt | 100 ants, 4 food sources, standard layout |
| Easy | maps/easy.txt | 50 ants, 3 close food sources — good for learning |
| Swarm | maps/swarm.txt | 200 ants, 6 food sources — all trails form simultaneously |
| Obstacles | maps/obstacle.txt | 120 ants, two walls with gaps — ants route around them |

---

## Creating Custom Maps

Copy any .txt file from maps/ and edit the values. All settings are validated on load with clear error messages.

```
# Grid size
grid_width  = 80        # cells wide
grid_height = 60        # cells tall
cell_size   = 10        # pixels per cell

# Simulation tuning
ant_count        = 100  # 1 to 1000
evaporation_rate = 0.003  # 0.001 (slow) to 0.02 (fast)
fps              = 60

# Nest position (cell coordinates)
nest_x = 40
nest_y = 30

# Food sources: x,y,quantity
food = 15,10,300
food = 65,50,250

# Obstacle rectangles: x1,y1,x2,y2
obstacle = 26,0,27,40
```

---

## File Structure

```
ant_colony/
|
+-- main.py         Start menu, simulation loop, drawing helpers
+-- config.py       Config class: reads and validates map files with regex
+-- world.py        World class: pheromone grid, obstacles, food management
+-- colony.py       Colony class: manages all ants, tracks food collected
+-- ant.py          Ant class: two-state agent (SEARCHING / RETURNING)
+-- food.py         Food class: source with quantity and depletion tracking
|
+-- config.txt      Default map
+-- maps/
    +-- easy.txt
    +-- swarm.txt
    +-- obstacle.txt
```

---

## Advanced Programming Concepts Used

| Concept | Where |
|---------|-------|
| Object-Oriented Programming | 5 classes (Config, World, Food, Ant, Colony) with encapsulation and properties |
| Recursion | Colony.count_carrying(index=0) recursively counts ants in RETURNING state |
| Regular Expressions | Config uses 4 compiled regex patterns to parse and validate config file lines |
| File I/O | Config reads map files with open(..., encoding="utf-8"); supports custom maps |
| Error Handling | try/except in Config._load() and main() with line-specific error messages |
| Data Structures | 2D list (pheromone grid), set (O(1) obstacle lookup), list (ants, food, path) |

---

## Visual Guide

| Element | Appearance |
|---------|-----------|
| Amber circle | Colony nest |
| Bright green square | Food source (fades as depleted) |
| Dark grey square | Depleted food source |
| Dark slate block | Obstacle (impassable wall) |
| Small grey dot | Ant searching for food |
| Small yellow dot | Ant carrying food home |
| Blue gradient | Pheromone trail (brighter = stronger / fresher) |

Press H during the simulation to show this legend on screen.

---

## Known Behaviours

- **Ants that reset** — ants wandering more than 350 steps without finding food
  teleport back to the nest. This prevents stale ants accumulating in dead ends.
- **Trails that fade** — when a food source is depleted, pheromone evaporation
  erases the trail over time, freeing ants to explore other sources.
- **Early randomness** — for the first 30-60 seconds ants look disorganised.
  This is the exploration phase. Once the first few ants return with food,
  reinforcement builds the trails rapidly.

---

COMP9001 — The University of Sydney, Semester 1 2026
