# Assignment 1 — Building and Running Mazes

## Overview

This program generates a **perfect maze** (no cycles, every cell reachable) using a depth-first search "mouse eating walls" algorithm, then solves it using backtracking. A single Tkinter window handles both modes — Base and Challenge — and can be re-run as many times as you like without restarting.

---

## How to Run

```bash
python maze.py
```

A window opens immediately. Select a mode with the radio buttons, then click **▶ Run**. When the animation finishes the button re-enables so you can run again, switch modes, or do both.

---

## Wall Representation

The maze uses two 2D arrays sized `[R+1][C]` where `R` is the number of real rows and `C` is the number of columns.

### `northWall[i][j]`

Stores the **north (top) wall** of cell `(i, j)`.

- `northWall[i][j] = 1` — wall is intact
- `northWall[i][j] = 0` — wall has been eaten (opening exists)

**Row 0 is a phantom row** of cells that sit conceptually below the real maze. The north walls of phantom row 0 form the **bottom boundary** of the maze. So `northWall[0][j] = 1` means the bottom edge wall at column `j` is solid; `northWall[0][j] = 0` means there is an opening at the bottom edge under column `j`.

Real maze rows are indexed `1` through `R`, with row `1` at the bottom of the display and row `R` at the top.

### `eastWall[i][j]`

Stores the **east (right) wall** of cell `(i, j)`.

- `eastWall[i][j] = 1` — wall is intact
- `eastWall[i][j] = 0` — wall has been eaten (opening exists)

**Special case — left boundary:** `eastWall[i][0]` doubles as the left-boundary wall for row `i`. When `eastWall[i][0] = 0`, there is an opening in the left edge of the maze at row `i`. This follows the assignment's convention of reusing the east-wall array for the western boundary rather than introducing a separate `westWall` array.

### Shared wall convention

When two adjacent cells share a wall, only one array entry encodes it:

| Direction of move | Wall removed                                               |
| ----------------- | ---------------------------------------------------------- |
| North `(r → r+1)` | `northWall[r+1][c]` — north wall of the upper cell         |
| South `(r → r-1)` | `northWall[r][c]` — north wall of the current (lower) cell |
| East `(c → c+1)`  | `eastWall[r][c]` — east wall of the left cell              |
| West `(c → c-1)`  | `eastWall[r][c-1]` — east wall of the (now) right cell     |

The `can_move` and `remove_wall_between` functions both follow this same table, so generation and solving are always consistent.

---

## Phase 1 — Maze Generation

Generation uses iterative **depth-first search** (a stack, not recursion) starting from a random cell.

```
Place mouse at random cell; mark visited; push to stack.
While stack is not empty:
    Peek at top cell (r, c).
    If it has unvisited neighbours:
        Pick one at random → (nr, nc).
        Eat the wall between (r, c) and (nr, nc).
        Mark (nr, nc) visited; push to stack.
    Else:
        Pop (r, c) — dead end, backtrack.
```

Every cell is visited exactly once, guaranteeing a **perfect maze**: fully connected with no cycles and exactly one path between any two cells.

After generation, `choose_start_end()` opens the boundary and sets the `S` and `E` markers (see Base and Challenge sections below).

### Why a stack rather than a queue?

Using a **stack** (DFS) makes the mouse carve long, winding corridors before backtracking. The result is a maze with few branches and deep, atmospheric passages — the classic "river" feel. It is harder to solve by eye.

Using a **queue** (BFS) instead would make the carving radiate outward from the starting cell in concentric waves. Every cell at distance 1 is carved before any cell at distance 2, and so on. The result is a maze with many short dead-ends clustered near the start and very few long corridors. BFS mazes tend to be easier to solve because the solution path is close to the shortest possible, and the structure feels more "bushy" than atmospheric.

---

## Phase 2 — Maze Solving

Solving uses iterative **backtracking** (same DFS pattern as generation) starting from `S`.

```
Push start onto stack; mark visited.
While stack is not empty:
    Peek at top cell (r, c) — draw it as the red dot.
    If (r, c) is the end cell:
        Reconstruct path via parent map → draw green solution line.
        Done.
    Find unvisited neighbours reachable through an open wall.
    If any exist:
        Pick one at random; record parent; push to stack.
    Else:
        Mark (r, c) as a dead end (blue dot); pop stack (backtrack).
```

Dead-end cells are tracked in a set and drawn as blue dots throughout the rest of the solve animation so the viewer can see which branches were explored and abandoned. The `visited` set prevents the solver from re-entering a dead-end cell, which has the same practical effect as "re-walling" it as described in the assignment notes.

---

## Base Mode (Required)

- The maze is **perfect** — no cycles, fully connected.
- Start `S` is on the **left edge** at a random row; an opening is cut in `eastWall[sr][0]`.
- End `E` is on the **right edge** at a random row; an opening is cut in `eastWall[er][C-1]`.
- The shoulder-to-the-wall rule works correctly on a perfect maze with edge openings.

---

### Extra wall eating (~1 in 20)

During generation, each time the mouse carves to a new cell, there is a `1 / extra_wall_chance` (~1 in 20 by default) chance that one additional wall to an already-visited neighbour is also eaten. This introduces a **cycle** — a second path connecting two previously separated cells — turning the perfect maze into an **imperfect (multiply-connected) maze**.

### Interior start and end

`choose_start_end()` places `S` and `E` at interior cells at least `max(1, min(R, C) // 4)` rows/columns away from every edge. No boundary openings are cut.

The combination of interior endpoints and cycles means a wall-follower can loop indefinitely around a cycle that encircles the endpoint without ever reaching it. The backtracking solver is immune because it tracks visited cells rather than following walls.

---

## Controls

| Control                                           | Purpose                                                   |
| ------------------------------------------------- | --------------------------------------------------------- |
| **Base (perfect, edge→edge)** radio button        | Generate a perfect maze with left/right boundary openings |
| **Challenge (cycles, interior S/E)** radio button | Generate a cyclic maze with interior start and end        |
| ** Run** button                                   | Generate and then solve with the selected mode            |

The button is disabled during animation to prevent double-firing. After each run completes it re-enables, allowing repeated runs or mode switches without restarting the program.

---
