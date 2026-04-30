import tkinter as tk
import random
import time

class PerfectMazeApp:
    def __init__(self, rows=15, cols=20, cell_size=30):
        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size

        # Setup main window
        self.root = tk.Tk()
        self.root.title("Maze Builder - Level 1")

        # Canvas size
        width = cols * cell_size + 2
        height = rows * cell_size + 2

        self.canvas = tk.Canvas(self.root, width=width, height=height, bg="white")
        self.canvas.pack()

        self.northWall = [[1 for _ in range(cols)] for _ in range(rows)]
        self.eastWall = [[1 for _ in range(cols)] for _ in range(rows)]

        self.visited = [[False for _ in range(cols)] for _ in range(rows)]

        self.start = None
        self.end = None
        self.solution_path = []
        self.draw_maze()


    def draw_maze(self, current=None):
        self.canvas.delete("all")

        for r in range(self.rows):
            for c in range(self.cols):

                x1 = c * self.cell_size + 1
                y1 = r * self.cell_size + 1
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                # North wall
                if self.northWall[r][c] == 1:
                    self.canvas.create_line(x1, y1, x2, y1, width=2)

                # East wall
                if self.eastWall[r][c] == 1:
                    self.canvas.create_line(x2, y1, x2, y2, width=2)

                # West boundary (left side)
                if c == 0:
                    self.canvas.create_line(x1, y1, x1, y2, width=2)

                # South boundary (bottom)
                if r == self.rows - 1:
                    self.canvas.create_line(x1, y2, x2, y2, width=2)

        if current:
            x = current[1] * self.cell_size + self.cell_size // 2
            y = current[0] * self.cell_size + self.cell_size // 2
            self.canvas.create_oval(x-5, y-5, x+5, y+5, fill="red")

            self.root.update()

    def neighbors(self, r, c):
        n = []
        if r > 0: n.append((r-1, c))
        if r < self.rows-1: n.append((r+1, c))
        if c > 0: n.append((r, c-1))
        if c < self.cols-1: n.append((r, c+1))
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

        # open entrance and exit
        self.start = (random.randrange(self.rows), 0)
        self.end = (random.randrange(self.rows), self.cols - 1)

        self.eastWall[self.start[0]][0] = 0
        self.eastWall[self.end[0]][self.cols - 1] = 0

        self.draw_maze()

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

        while stack:
            r, c = stack[-1]

            self.draw_maze(current=(r, c))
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
                stack.pop()

        # reconstruct path
        path = []
        cur = self.end
        while cur:
            path.append(cur)
            cur = parent[cur]
        path.reverse()

        self.solution_path = path

        # draw solution (green)
        for i in range(len(path)-1):
            r1, c1 = path[i]
            r2, c2 = path[i+1]

            x1 = c1 * self.cell_size + self.cell_size//2
            y1 = r1 * self.cell_size + self.cell_size//2
            x2 = c2 * self.cell_size + self.cell_size//2
            y2 = r2 * self.cell_size + self.cell_size//2

            self.canvas.create_line(x1, y1, x2, y2, fill="green", width=3)

        self.root.update()



    def run(self):
      self.generate_maze()
      self.solve_maze()
      self.root.mainloop()




if __name__ == "__main__":
    app = PerfectMazeApp()
    app.run()