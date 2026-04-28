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

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = PerfectMazeApp()
    app.run()