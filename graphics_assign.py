import tkinter as tk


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



    def draw_maze(self):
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







    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = PerfectMazeApp()
    app.run()