import random
import tkinter as tk
import time


# =============================================================================
# ASSIGNMENT NOTE — Queue vs Stack for generation:
#   Using a STACK (DFS) produces long, winding corridors with few branches —
#   the classic "river-like" perfect maze.
#   Using a QUEUE (BFS) would generate mazes where all paths radiate outward
#   from the starting cell in concentric waves, creating many short dead-ends
#   near the start and one long path to cells far away. The resulting maze
#   looks more "bushy" with lots of short branches rather than long passages.
#   BFS mazes tend to be easier to solve because the solution path is often
#   near the shortest possible; DFS mazes are harder and more atmospheric.
# =============================================================================


class PerfectMazeApp:
    """
    Maze representation (matches assignment spec exactly):

      northWall[i][j]:
        Row 0 is the PHANTOM ROW of cells BELOW the actual maze.
        The north walls of phantom row 0 make up the BOTTOM EDGE of the maze.
        Actual maze rows are indices 1 .. R  (self.rows real rows stored at [1..R]).
        So northWall[i][j] == 1 means the north wall of cell (i,j) is intact.

      eastWall[i][j]:
        eastWall[i][0] specifies gaps in the LEFT EDGE of the maze.
        eastWall[i][C-1] specifies the right-edge walls (standard east wall of
        the rightmost column).

    Internal row indexing:
        self.R  = number of real maze rows
        self.C  = number of columns
        Arrays are sized [R+1][C]:  row 0 = phantom, rows 1..R = real cells.
        "Row r" in the maze display maps to internal index r (1-based, bottom=1).
    """

    def __init__(
        self,
        rows=12,
        cols=16,
        cell_size=35,
        challenge_mode=False,   
        extra_wall_chance=0.05, 
        solve_step_delay=0.03,
        gen_step_delay=0.015,
    ):
        self.R = rows          
        self.C = cols
        self.cell_size = cell_size

        self.challenge_mode = challenge_mode
        self.extra_wall_chance = extra_wall_chance
        self.solve_step_delay = solve_step_delay
        self.gen_step_delay = gen_step_delay

        
        self.northWall = [[1] * self.C for _ in range(self.R + 1)]
        self.eastWall  = [[1] * self.C for _ in range(self.R + 1)]

        self.visited = [[False] * self.C for _ in range(self.R + 1)]

        self.solution_path = []
        self.start = None   
        self.end   = None
        self._running = False   
        # --- GUI ---
        self.root = tk.Tk()
        self.root.title("Perfect Maze — Generator & Solver")

        width  = self.C * cell_size + 2
        height = self.R * cell_size + 2
        self.canvas = tk.Canvas(self.root, width=width, height=height, bg="white")
        self.canvas.pack(pady=(4, 0))

        self.info_label   = tk.Label(self.root, text="Choose a mode and press Run.",
                                     font=("Arial", 10))
        self.info_label.pack()
        self.status_label = tk.Label(self.root, text="", font=("Arial", 9, "italic"))
        self.status_label.pack()

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=6)

        self.mode_var = tk.StringVar(value="base")

        tk.Radiobutton(btn_frame, text="Base (perfect, edge→edge)",
                       variable=self.mode_var, value="base",
                       font=("Arial", 9)).grid(row=0, column=0, padx=8)

        tk.Radiobutton(btn_frame, text="Challenge (cycles, interior S/E)",
                       variable=self.mode_var, value="challenge",
                       font=("Arial", 9)).grid(row=0, column=1, padx=8)

        self.run_btn = tk.Button(btn_frame, text="▶  Run",
                                 font=("Arial", 10, "bold"), width=10,
                                 command=self._on_run)
        self.run_btn.grid(row=0, column=2, padx=12)

    
    def cell_top_left(self, r, c):
        """Top-left pixel of real cell (r, c)  [r is 1-based]."""
        x1 = c * self.cell_size + 1
        y1 = (self.R - r) * self.cell_size + 1
        return x1, y1

    def cell_center(self, r, c):
        x1, y1 = self.cell_top_left(r, c)
        return x1 + self.cell_size // 2, y1 + self.cell_size // 2

    
    def draw_maze(self, current=None, dead_ends=None, show_solution=False):
        self.canvas.delete("all")
        if dead_ends is None:
            dead_ends = set()

        for r in range(1, self.R + 1):        
            for c in range(self.C):
                x1, y1 = self.cell_top_left(r, c)
                x2, y2 = x1 + self.cell_size, y1 + self.cell_size

                if self.northWall[r][c] == 1:
                    self.canvas.create_line(x1, y1, x2, y1, width=2)

                if self.eastWall[r][c] == 1:
                    self.canvas.create_line(x2, y1, x2, y2, width=2)

               
                if c == 0 and self.eastWall[r][0] == 1:
                    self.canvas.create_line(x1, y1, x1, y2, width=2)


                if r == 1 and self.northWall[0][c] == 1:
                    self.canvas.create_line(x1, y2, x2, y2, width=2)

        # Solution path (green)
        if show_solution and self.solution_path:
            for i in range(len(self.solution_path) - 1):
                r1, c1 = self.solution_path[i]
                r2, c2 = self.solution_path[i + 1]
                x1, y1 = self.cell_center(r1, c1)
                x2, y2 = self.cell_center(r2, c2)
                self.canvas.create_line(x1, y1, x2, y2,
                                        fill="#00CC00", width=4, capstyle=tk.ROUND)

        # Dead ends (blue dots)
        for r, c in dead_ends:
            x, y = self.cell_center(r, c)
            self.canvas.create_oval(x-5, y-5, x+5, y+5,
                                    fill="#4488FF", outline="#2244AA", width=1)

        # Current cell (red dot)
        if current:
            r, c = current
            x, y = self.cell_center(r, c)
            self.canvas.create_oval(x-7, y-7, x+7, y+7,
                                    fill="#FF4444", outline="#CC0000", width=2)
            self.canvas.create_oval(x-3, y-3, x+3, y+3, fill="white", outline="")

        # Start (green S) and End (red E)
        if self.start:
            x, y = self.cell_center(*self.start)
            self.canvas.create_rectangle(x-8, y-8, x+8, y+8,
                                         fill="#90EE90", outline="darkgreen", width=1)
            self.canvas.create_text(x, y, text="S", fill="darkgreen",
                                    font=("Arial", 12, "bold"))
        if self.end:
            x, y = self.cell_center(*self.end)
            self.canvas.create_rectangle(x-8, y-8, x+8, y+8,
                                         fill="#FFB6C1", outline="darkred", width=1)
            self.canvas.create_text(x, y, text="E", fill="darkred",
                                    font=("Arial", 12, "bold"))

        self.root.update()

    
    def get_neighbors(self, r, c):
        """Return valid (real) neighbour cells of (r, c)."""
        out = []
        if r + 1 <= self.R:   out.append((r + 1, c))   # north
        if r - 1 >= 1:        out.append((r - 1, c))   # south
        if c + 1 < self.C:    out.append((r, c + 1))   # east
        if c - 1 >= 0:        out.append((r, c - 1))   # west
        return out

    def get_unvisited_neighbors(self, r, c):
        return [n for n in self.get_neighbors(r, c)
                if not self.visited[n[0]][n[1]]]

    def remove_wall_between(self, r1, c1, r2, c2):
        """
        Remove the shared wall between adjacent cells using the assignment's
        northWall / eastWall convention.

        northWall[i][j] is the TOP wall of cell (i, j).
        Moving from (r1,c1) to (r2,c2):
          • r2 = r1+1  (north): remove northWall of the upper cell → northWall[r2][c2] = 0
          • r2 = r1-1  (south): remove northWall of the lower cell → northWall[r1][c1] = 0
                                 (because northWall[r1][c1] is the boundary between r1 and r1-1)
          • c2 = c1+1  (east):  remove eastWall[r1][c1] = 0
          • c2 = c1-1  (west):  remove eastWall[r2][c2] = 0
        """
        if   r2 == r1 + 1:   self.northWall[r2][c2] = 0
        elif r2 == r1 - 1:   self.northWall[r1][c1] = 0
        elif c2 == c1 + 1:   self.eastWall[r1][c1]  = 0
        elif c2 == c1 - 1:   self.eastWall[r2][c2]  = 0

    def can_move(self, r, c, nr, nc):
        """
        Returns True if the wall between (r,c) and adjacent (nr,nc) is absent.
        Mirrors the same convention as remove_wall_between.
        """
        if   nr == r + 1:  return self.northWall[nr][nc] == 0   # going north
        elif nr == r - 1:  return self.northWall[r][c]   == 0   # going south
        elif nc == c + 1:  return self.eastWall[r][c]    == 0   # going east
        elif nc == c - 1:  return self.eastWall[nr][nc]  == 0   # going west
        return False

    
    def open_left_edge(self, r):
        """Create a gap in the left boundary at real row r."""
        self.eastWall[r][0] = 0

    def open_right_edge(self, r):
        """Create a gap in the right boundary at real row r."""
        self.eastWall[r][self.C - 1] = 0

    def open_top_edge(self, c):
        """Create a gap in the top boundary at column c."""
        self.northWall[self.R][c] = 0

    def open_bottom_edge(self, c):
        """
        Create a gap in the bottom boundary at column c.
        The phantom row 0's northWall encodes the bottom edge.
        """
        self.northWall[0][c] = 0

    
    def choose_start_end(self):
        """
        Base requirement: left-edge opening → right-edge opening.
        Challenge (bonus): interior cells, so shoulder-to-the-wall fails.
        """
        if not self.challenge_mode:
            # --- Base: openings on left and right boundary edges ---
            sr = random.randint(1, self.R)
            er = random.randint(1, self.R)
            self.start = (sr, 0)
            self.end   = (er, self.C - 1)
            self.open_left_edge(sr)
            self.open_right_edge(er)
        else:
            
            margin = max(1, min(self.R, self.C) // 4)
            sr = random.randint(1 + margin, self.R - margin)
            sc = random.randint(margin, self.C - 1 - margin)
            er = random.randint(1 + margin, self.R - margin)
            ec = random.randint(margin, self.C - 1 - margin)
            # Make sure they're not the same cell
            while (er, ec) == (sr, sc):
                er = random.randint(1 + margin, self.R - margin)
                ec = random.randint(margin, self.C - 1 - margin)
            self.start = (sr, sc)
            self.end   = (er, ec)
            
    def generate_maze(self):
        # Reset all walls to intact
        for i in range(self.R + 1):
            for j in range(self.C):
                self.northWall[i][j] = 1
                self.eastWall[i][j]  = 1
                if i >= 1:
                    self.visited[i][j] = False

        self.solution_path = []
        self.start = None
        self.end   = None

        # Place mouse at a random real cell
        r = random.randint(1, self.R)
        c = random.randint(0, self.C - 1)

        stack = [(r, c)]
        self.visited[r][c] = True
        cells_visited = 1
        total_cells   = self.R * self.C

        while stack:
            r, c = stack[-1]
            unvisited = self.get_unvisited_neighbors(r, c)

            self.status_label.config(
                text=f"Generating: visited {cells_visited}/{total_cells} cells")
            self.draw_maze(current=(r, c))
            time.sleep(self.gen_step_delay)

            if unvisited:
                # Choose one candidate randomly, push the rest (implicitly via stack)
                nr, nc = random.choice(unvisited)
                self.remove_wall_between(r, c, nr, nc)
                self.visited[nr][nc] = True
                stack.append((nr, nc))
                cells_visited += 1

                
                if self.challenge_mode and random.random() < self.extra_wall_chance:
                    visited_nbrs = [
                        (ar, ac) for (ar, ac) in self.get_neighbors(r, c)
                        if self.visited[ar][ac] and (ar, ac) != (nr, nc)
                    ]
                    if visited_nbrs:
                        xr, xc = random.choice(visited_nbrs)
                        self.remove_wall_between(r, c, xr, xc)
            else:
                # Dead end — backtrack (pop the stack)
                stack.pop()

        self.choose_start_end()
        self.info_label.config(text="✓ Maze generation complete!")
        self.status_label.config(
            text=f"Start: {self.start}  End: {self.end}  "
                 f"({'challenge' if self.challenge_mode else 'perfect'})")
        self.draw_maze()
        time.sleep(0.8)


    def solve_maze(self):
        if not self.start or not self.end:
            raise ValueError("Start/end not set.")

        stack   = [self.start]
        visited = {self.start}
        parent  = {self.start: None}
        dead_ends = set()

        self.info_label.config(text="Solving maze…")

        while stack:
            r, c = stack[-1]
            self.draw_maze(current=(r, c), dead_ends=dead_ends)
            self.status_label.config(text=f"Solving: at cell ({r}, {c})")
            time.sleep(self.solve_step_delay)

            if (r, c) == self.end:
                # Reconstruct path
                path, cur = [], self.end
                while cur is not None:
                    path.append(cur)
                    cur = parent[cur]
                path.reverse()
                self.solution_path = path
                self.info_label.config(
                    text=f"✓ Solved!  Path length: {len(path)} cells")
                self.draw_maze(show_solution=True, dead_ends=dead_ends)
                time.sleep(1.0)
                return

            # Try each neighbour
            unvisited_moves = [
                (nr, nc) for (nr, nc) in self.get_neighbors(r, c)
                if self.can_move(r, c, nr, nc) and (nr, nc) not in visited
            ]

            if unvisited_moves:
                nxt = random.choice(unvisited_moves)
                parent[nxt] = (r, c)
                visited.add(nxt)
                stack.append(nxt)
            else:
                # Dead end — mark blue and backtrack
                dead_ends.add((r, c))
                stack.pop()
               

        self.info_label.config(text="✗ No path found. (Unexpected for a connected maze.)")
        self.draw_maze(dead_ends=dead_ends)
        time.sleep(1.0)

    
    def _on_run(self):
        if self._running:
            return  
        self._running = True
        self.run_btn.config(state=tk.DISABLED)

        self.challenge_mode = (self.mode_var.get() == "challenge")

        mode_label = ("CHALLENGE (cycles + interior endpoints)"
                      if self.challenge_mode else "PERFECT (no cycles, edge-to-edge)")
        print("=" * 65)
        print("  PERFECT MAZE GENERATOR & SOLVER")
        print(f"  Mode : {mode_label}")
        print(f"  Size : {self.R} rows × {self.C} columns")
        print("=" * 65)

        self.generate_maze()
        self.solve_maze()

        self.run_btn.config(state=tk.NORMAL)
        self._running = False

    
    def run(self):
        self.root.mainloop()



if __name__ == "__main__":
    app = PerfectMazeApp(
        rows=12,
        cols=16,
        cell_size=35,
        extra_wall_chance=0.05,
        gen_step_delay=0.015,
        solve_step_delay=0.03,
    )
    app.run()


