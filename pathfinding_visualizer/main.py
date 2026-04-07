import tkinter as tk
from tkinter import ttk
import subprocess
import sys
import os


class PathfindingLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("Pathfinding Visualizer Launcher")
        self.root.geometry("400x250")

        main_frame = ttk.Frame(root, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            main_frame, text="Pathfinding Visualizers", font=("Arial", 16, "bold")
        ).pack(pady=20)

        ttk.Label(main_frame, text="Select a visualizer:", font=("Arial", 12)).pack(
            pady=10
        )

        graph_btn = ttk.Button(
            main_frame, text="Graph Visualizer (8 Nodes)", command=self.launch_graph
        )
        graph_btn.pack(fill=tk.X, pady=10)

        grid_btn = ttk.Button(
            main_frame, text="Grid Visualizer (20x20)", command=self.launch_grid
        )
        grid_btn.pack(fill=tk.X, pady=10)

        ttk.Separator(main_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=20)

        ttk.Label(
            main_frame,
            text="Graph: A*, BFS, DFS, Dijkstra, Greedy\nGrid: Same algorithms with walls",
            font=("Arial", 9),
            foreground="gray",
        ).pack()

    def launch_graph(self):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        subprocess.Popen(
            [sys.executable, os.path.join(script_dir, "graph_visualizer.py")]
        )

    def launch_grid(self):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        subprocess.Popen(
            [sys.executable, os.path.join(script_dir, "grid_visualizer.py")]
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = PathfindingLauncher(root)
    root.mainloop()
