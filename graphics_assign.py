import tkinter as tk
import random
import time


class PerfectMazeApp:
    def __init__(self, rows=15, cols=20, cell_size=30):
        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size

        # Window
        self.root = tk.Tk()
        self.root.title("Perfect Maze Generator & Solver")

        width = cols * cell_size + 2
        height = rows * cell_size + 2

        self.canvas = tk.Canvas(self.root, width=width, height=height, bg="white")
        self.canvas.pack()

        # Maze data
        self.northWall = [[1 for _ in range(cols)] for _ in range(rows)]
        self.eastWall = [[1 for _ in range(cols)] for _ in range(rows)]
        self.visited = [[False for _ in range(cols)] for _ in range(rows)]

        self.start = None
        self.end = None
        self.solution_path = []

        self.draw_maze()

    # ---------------- DRAWING ----------------
    def draw_maze(self, current=None, dead_ends=None, show_solution=False):
        self.canvas.delete("all")

        if dead_ends is None:
            dead_ends = set()

        for r in range(self.rows):
            for c in range(self.cols):

                x1 = c * self.cell_size + 1
                y1 = r * self.cell_size + 1
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                # Walls
                if self.northWall[r][c]:
                    self.canvas.create_line(x1, y1, x2, y1, width=2)

                if self.eastWall[r][c]:
                    self.canvas.create_line(x2, y1, x2, y2, width=2)

                if c == 0:
                    self.canvas.create_line(x1, y1, x1, y2, width=2)

                if r == self.rows - 1:
                    self.canvas.create_line(x1, y2, x2, y2, width=2)

        # Solution path
        if show_solution:
            for i in range(len(self.solution_path) - 1):
                r1, c1 = self.solution_path[i]
                r2, c2 = self.solution_path[i + 1]

                x1 = c1 * self.cell_size + self.cell_size // 2
                y1 = r1 * self.cell_size + self.cell_size // 2
                x2 = c2 * self.cell_size + self.cell_size // 2
                y2 = r2 * self.cell_size + self.cell_size // 2

                self.canvas.create_line(x1, y1, x2, y2, fill="green", width=3)

        # Dead ends
        for r, c in dead_ends:
            x = c * self.cell_size + self.cell_size // 2
            y = r * self.cell_size + self.cell_size // 2
            self.canvas.create_oval(x-4, y-4, x+4, y+4, fill="blue")

        # Current position
        if current:
            x = current[1] * self.cell_size + self.cell_size // 2
            y = current[0] * self.cell_size + self.cell_size // 2
            self.canvas.create_oval(x-6, y-6, x+6, y+6, fill="red")

        # Start
        if self.start:
            x = self.start[1] * self.cell_size + self.cell_size // 2
            y = self.start[0] * self.cell_size + self.cell_size // 2
            self.canvas.create_text(x, y, text="S", fill="darkgreen", font=("Arial", 12, "bold"))

        # End
        if self.end:
            x = self.end[1] * self.cell_size + self.cell_size // 2
            y = self.end[0] * self.cell_size + self.cell_size // 2
            self.canvas.create_text(x, y, text="E", fill="darkred", font=("Arial", 12, "bold"))

        self.root.update()

    # ---------------- HELPERS ----------------
    def neighbors(self, r, c):
        n = []
        if r > 0: n.append((r-1, c))
        if r < self.rows - 1: n.append((r+1, c))
        if c > 0: n.append((r, c-1))
        if c < self.cols - 1: n.append((r, c+1))
        return n

    def unvisited_neighbors(self, r, c):
        return [n for n in self.neighbors(r, c) if not self.visited[n[0]][n[1]]]

    def remove_wall(self, r1, c1, r2, c2):
        if r2 == r1 - 1:
            self.northWall[r1][c1] = 0
        elif r2 == r1 + 1:
            self.northWall[r2][c2] = 0
        elif c2 == c1 + 1:
            self.eastWall[r1][c1] = 0
        elif c2 == c1 - 1:
            self.eastWall[r2][c2] = 0

    # ---------------- GENERATE ----------------
    def generate_maze(self):
        r, c = random.randrange(self.rows), random.randrange(self.cols)

        stack = [(r, c)]
        self.visited[r][c] = True

        while stack:
            r, c = stack[-1]
            neighbors = self.unvisited_neighbors(r, c)

            self.draw_maze(current=(r, c))
            time.sleep(0.02)

            if neighbors:
                nr, nc = random.choice(neighbors)
                self.remove_wall(r, c, nr, nc)
                self.visited[nr][nc] = True
                stack.append((nr, nc))
            else:
                stack.pop()

        # Entrance & Exit
        self.start = (random.randrange(self.rows), 0)
        self.end = (random.randrange(self.rows), self.cols - 1)

        self.eastWall[self.start[0]][0] = 0
        self.eastWall[self.end[0]][self.cols - 1] = 0

        self.draw_maze()

    # ---------------- SOLVE ----------------
    def can_move(self, r, c, nr, nc):
        if nr == r - 1:
            return self.northWall[r][c] == 0
        if nr == r + 1:
            return self.northWall[nr][nc] == 0
        if nc == c + 1:
            return self.eastWall[r][c] == 0
        if nc == c - 1:
            return self.eastWall[nr][nc] == 0
        return False

    def solve_maze(self):
        stack = [self.start]
        visited = {self.start}
        parent = {self.start: None}
        dead_ends = set()

        while stack:
            r, c = stack[-1]

            self.draw_maze(current=(r, c), dead_ends=dead_ends)
            time.sleep(0.03)

            if (r, c) == self.end:
                break

            moves = []
            for nr, nc in self.neighbors(r, c):
                if self.can_move(r, c, nr, nc):
                    moves.append((nr, nc))

            unvisited = [m for m in moves if m not in visited]

            if unvisited:
                nxt = random.choice(unvisited)
                parent[nxt] = (r, c)
                visited.add(nxt)
                stack.append(nxt)
            else:
                dead_ends.add((r, c))
                stack.pop()

        # Reconstruct path
        path = []
        cur = self.end
        while cur is not None:
            path.append(cur)
            cur = parent[cur]
        path.reverse()

        self.solution_path = path

        # Draw final solution
        self.draw_maze(show_solution=True, dead_ends=dead_ends)
        time.sleep(1)

    # ---------------- RUN ----------------
    def run(self):
        self.generate_maze()
        self.solve_maze()
        self.root.mainloop()


# ---------------- MAIN ----------------
if __name__ == "__main__":
    app = PerfectMazeApp()
    app.run()