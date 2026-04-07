import tkinter as tk
from tkinter import ttk
import math
from collections import deque


class GridVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Grid Pathfinding Visualizer")
        self.root.geometry("1200x700")

        self.grid_size = 20
        self.cell_size = 25
        self.grid = [[0 for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        self.start_pos = None
        self.end_pos = None
        self.algorithm_running = False
        self.paused = False
        self.animation_speed = 50
        self.obstacle_probability = 0.3
        self.randomize_grid()

        self.create_ui()
        self.draw_grid()

    def randomize_grid(self):
        import random

        for i in range(self.grid_size):
            for j in range(self.grid_size):
                if random.random() < self.obstacle_probability:
                    self.grid[i][j] = 1
                else:
                    self.grid[i][j] = 0

        self.start_pos = (2, 2)
        self.end_pos = (self.grid_size - 3, self.grid_size - 3)
        self.grid[self.start_pos[0]][self.start_pos[1]] = 0
        self.grid[self.end_pos[0]][self.end_pos[1]] = 0

    def create_ui(self):
        control_frame = ttk.Frame(self.root)
        control_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)

        row1_frame = ttk.Frame(control_frame)
        row1_frame.pack(fill=tk.X, pady=2)
        self.generate_btn = ttk.Button(
            row1_frame, text="Generate New Grid", command=self.generate_new_grid
        )
        self.generate_btn.pack(side=tk.LEFT, padx=5)

        self.set_start_btn = ttk.Button(
            row1_frame, text="Set Start", command=self.set_start_mode
        )
        self.set_start_btn.pack(side=tk.LEFT, padx=5)

        self.set_end_btn = ttk.Button(
            row1_frame, text="Set End", command=self.set_end_mode
        )
        self.set_end_btn.pack(side=tk.LEFT, padx=5)

        self.set_wall_btn = ttk.Button(
            row1_frame, text="Set Wall", command=self.set_wall_mode
        )
        self.set_wall_btn.pack(side=tk.LEFT, padx=5)

        self.reset_btn = ttk.Button(
            row1_frame, text="Reset Path", command=self.reset_path
        )
        self.reset_btn.pack(side=tk.LEFT, padx=5)

        row2_frame = ttk.Frame(control_frame)
        row2_frame.pack(fill=tk.X, pady=2)

        algorithms = [
            ("A*", self.run_astar),
            ("BFS", self.run_bfs),
            ("DFS", self.run_dfs),
            ("Dijkstra", self.run_dijkstra),
            ("Greedy", self.run_greedy),
        ]

        for name, func in algorithms:
            btn = ttk.Button(row2_frame, text=name, command=func)
            btn.pack(side=tk.LEFT, padx=5)

        row3_frame = ttk.Frame(control_frame)
        row3_frame.pack(fill=tk.X, pady=2)

        self.pause_btn = ttk.Button(row3_frame, text="Pause", command=self.toggle_pause)
        self.pause_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = ttk.Button(row3_frame, text="Stop", command=self.stop_animation)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        speed_frame = ttk.Frame(row3_frame)
        speed_frame.pack(side=tk.LEFT, padx=10)
        ttk.Label(speed_frame, text="Speed:").pack(side=tk.LEFT)
        self.speed_scale = ttk.Scale(
            speed_frame, from_=1, to=100, orient=tk.HORIZONTAL, length=120
        )
        self.speed_scale.set(50)
        self.speed_scale.pack(side=tk.LEFT, padx=5)
        ttk.Label(speed_frame, text="(1=Slow, 100=Fast)").pack(side=tk.LEFT)

        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        canvas_width = self.grid_size * self.cell_size
        canvas_height = self.grid_size * self.cell_size

        self.canvas = tk.Canvas(
            main_frame, bg="white", width=canvas_width, height=canvas_height
        )
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        info_frame = ttk.Frame(main_frame)
        info_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=10)

        ttk.Label(info_frame, text="Algorithm Info", font=("Arial", 12, "bold")).pack(
            pady=5
        )

        self.info_text = tk.Text(info_frame, width=40, height=15, wrap=tk.WORD)
        self.info_text.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            info_frame, text="Queue/Stack State", font=("Arial", 12, "bold")
        ).pack(pady=5)

        self.queue_text = tk.Text(info_frame, width=40, height=10, wrap=tk.WORD)
        self.queue_text.pack(fill=tk.BOTH, expand=True)

        self.current_mode = None
        self.cell_colors = {
            0: "white",
            1: "black",
            2: "lightgreen",
            3: "lightsalmon",
            4: "yellow",
            5: "lightblue",
            6: "orange",
        }

    def draw_grid(self):
        self.canvas.delete("all")

        for i in range(self.grid_size):
            for j in range(self.grid_size):
                x1 = j * self.cell_size
                y1 = i * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                fill_color = self.cell_colors[self.grid[i][j]]

                if (i, j) == self.start_pos:
                    fill_color = "lightgreen"
                elif (i, j) == self.end_pos:
                    fill_color = "lightsalmon"

                self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=fill_color, outline="lightgray", width=1
                )

    def on_canvas_click(self, event):
        if self.algorithm_running:
            return

        j = event.x // self.cell_size
        i = event.y // self.cell_size

        if i >= self.grid_size or j >= self.grid_size:
            return

        if self.current_mode == "start":
            if self.grid[i][j] != 1:
                self.start_pos = (i, j)
                self.draw_grid()
        elif self.current_mode == "end":
            if self.grid[i][j] != 1:
                self.end_pos = (i, j)
                self.draw_grid()
        elif self.current_mode == "wall":
            if (i, j) != self.start_pos and (i, j) != self.end_pos:
                self.grid[i][j] = 1 if self.grid[i][j] == 0 else 0
                self.draw_grid()

    def set_start_mode(self):
        self.current_mode = "start"
        self.info_text.delete("1.0", tk.END)
        self.info_text.insert(tk.END, "Click on grid to set START position")

    def set_end_mode(self):
        self.current_mode = "end"
        self.info_text.delete("1.0", tk.END)
        self.info_text.insert(tk.END, "Click on grid to set END position")

    def set_wall_mode(self):
        self.current_mode = "wall"
        self.info_text.delete("1.0", tk.END)
        self.info_text.insert(tk.END, "Click on grid to toggle WALLS")

    def generate_new_grid(self):
        self.reset_path()
        self.randomize_grid()
        self.draw_grid()

    def reset_path(self):
        self.algorithm_running = False
        self.paused = False
        self.pause_btn.config(text="Pause")
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                if self.grid[i][j] not in [0, 1]:
                    self.grid[i][j] = 0
        self.draw_grid()
        self.info_text.delete("1.0", tk.END)
        self.queue_text.delete("1.0", tk.END)

    def toggle_pause(self):
        if not self.algorithm_running or not self.is_alive():
            return
        self.paused = not self.paused
        if self.paused:
            self.pause_btn.config(text="Resume")
            self.info_text.insert(tk.END, "\n--- PAUSED ---\n")
        else:
            self.pause_btn.config(text="Pause")
            self.info_text.insert(tk.END, "\n--- RESUMED ---\n")

    def is_alive(self):
        try:
            return self.root.winfo_exists()
        except:
            return False

    def wait_if_paused(self):
        while self.paused and self.algorithm_running and self.is_alive():
            self.root.update()
            self.root.after(50)

    def stop_animation(self):
        self.algorithm_running = False
        self.paused = False
        self.pause_btn.config(text="Pause")

    def get_neighbors(self, pos):
        i, j = pos
        neighbors = []
        directions = [
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1),
            (-1, -1),
            (-1, 1),
            (1, -1),
            (1, 1),
        ]

        for di, dj in directions:
            ni, nj = i + di, j + dj
            if 0 <= ni < self.grid_size and 0 <= nj < self.grid_size:
                if self.grid[ni][nj] != 1:
                    weight = 1 if di == 0 or dj == 0 else 1.414
                    neighbors.append(((ni, nj), weight))
        return neighbors

    def heuristic(self, pos):
        return math.sqrt(
            (pos[0] - self.end_pos[0]) ** 2 + (pos[1] - self.end_pos[1]) ** 2
        )

    def update_visual(self, pos, color_type):
        i, j = pos
        if self.grid[i][j] not in [0, 1]:
            return
        self.grid[i][j] = color_type
        x1 = j * self.cell_size
        y1 = i * self.cell_size
        x2 = x1 + self.cell_size
        y2 = y1 + self.cell_size

        fill_color = self.cell_colors[color_type]

        if pos == self.start_pos:
            fill_color = "lightgreen"
        elif pos == self.end_pos:
            fill_color = "lightsalmon"

        self.canvas.create_rectangle(
            x1, y1, x2, y2, fill=fill_color, outline="lightgray", width=1, tags="cell"
        )

    def visualize_path(self, path):
        for pos in path:
            if not self.is_alive():
                return
            if pos != self.start_pos and pos != self.end_pos:
                self.update_visual(pos, 5)
                self.root.update()
                self.root.after(30)

    def get_animation_delay(self):
        speed = self.speed_scale.get()
        return int(210 - (speed * 2))

    def run_astar(self):
        self.reset_path()
        self.paused = False
        self.pause_btn.config(text="Pause")
        self.algorithm_running = True
        self.info_text.insert(tk.END, "=== A* Algorithm ===\n")

        open_set = [(0, self.start_pos)]
        came_from = {}
        g_score = {self.start_pos: 0}

        visited_order = []

        while open_set and self.algorithm_running:
            self.wait_if_paused()
            if not self.algorithm_running:
                break

            open_set.sort(key=lambda x: x[0])
            _, current = open_set.pop(0)

            if current in visited_order:
                continue
            visited_order.append(current)

            self.info_text.insert(tk.END, f"Visiting: {current}\n")
            queue_state = f"Open Set size: {len(open_set)}"
            self.queue_text.delete("1.0", tk.END)
            self.queue_text.insert(tk.END, queue_state)

            if current != self.start_pos and current != self.end_pos:
                self.update_visual(current, 4)

            if not self.is_alive():
                return
            self.root.update()
            self.root.after(self.get_animation_delay())

            if not self.is_alive():
                return

            if current == self.end_pos:
                path = self.reconstruct_path(came_from, current)
                self.info_text.insert(tk.END, f"Path found! Length: {len(path)}\n")
                self.visualize_path(path)
                self.algorithm_running = False
                return

            for neighbor, weight in self.get_neighbors(current):
                if neighbor in visited_order:
                    continue

                tentative_g = g_score.get(current, float("inf")) + weight

                if tentative_g < g_score.get(neighbor, float("inf")):
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    f_score = tentative_g + self.heuristic(neighbor)

                    if not any(n == neighbor for _, n in open_set):
                        open_set.append((f_score, neighbor))

        if self.is_alive():
            self.info_text.insert(tk.END, "No path found!\n")
        self.algorithm_running = False

    def run_bfs(self):
        self.reset_path()
        self.paused = False
        self.pause_btn.config(text="Pause")
        self.algorithm_running = True
        self.info_text.insert(tk.END, "=== BFS Algorithm ===\n")

        queue = deque([self.start_pos])
        came_from = {self.start_pos: None}
        visited = {self.start_pos}

        while queue and self.algorithm_running:
            self.wait_if_paused()
            if not self.algorithm_running:
                break

            current = queue.popleft()

            self.info_text.insert(tk.END, f"Dequeued: {current}\n")
            queue_state = f"Queue: {list(queue)[:10]}"
            self.queue_text.delete("1.0", tk.END)
            self.queue_text.insert(tk.END, queue_state)

            if current != self.start_pos and current != self.end_pos:
                self.update_visual(current, 4)

            if not self.is_alive():
                return
            self.root.update()
            self.root.after(self.get_animation_delay())

            if not self.is_alive():
                return

            if current == self.end_pos:
                path = self.reconstruct_path(came_from, current)
                self.info_text.insert(tk.END, f"Path found! Length: {len(path)}\n")
                self.visualize_path(path)
                self.algorithm_running = False
                return

            for neighbor, _ in self.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    came_from[neighbor] = current
                    queue.append(neighbor)

        if self.is_alive():
            self.info_text.insert(tk.END, "No path found!\n")
        self.algorithm_running = False

    def run_dfs(self):
        self.reset_path()
        self.paused = False
        self.pause_btn.config(text="Pause")
        self.algorithm_running = True
        self.info_text.insert(tk.END, "=== DFS Algorithm ===\n")

        stack = [self.start_pos]
        came_from = {self.start_pos: None}
        visited = {self.start_pos}

        while stack and self.algorithm_running:
            self.wait_if_paused()
            if not self.algorithm_running:
                break

            current = stack.pop()

            self.info_text.insert(tk.END, f"Popped: {current}\n")
            stack_state = f"Stack: {list(stack)[:10]}"
            self.queue_text.delete("1.0", tk.END)
            self.queue_text.insert(tk.END, stack_state)

            if current != self.start_pos and current != self.end_pos:
                self.update_visual(current, 4)

            if not self.is_alive():
                return
            self.root.update()
            self.root.after(self.get_animation_delay())

            if not self.is_alive():
                return

            if current == self.end_pos:
                path = self.reconstruct_path(came_from, current)
                self.info_text.insert(tk.END, f"Path found! Length: {len(path)}\n")
                self.visualize_path(path)
                self.algorithm_running = False
                return

            neighbors = self.get_neighbors(current)
            neighbors.reverse()
            for neighbor, _ in neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)
                    came_from[neighbor] = current
                    stack.append(neighbor)

        if self.is_alive():
            self.info_text.insert(tk.END, "No path found!\n")
        self.algorithm_running = False

    def run_dijkstra(self):
        self.reset_path()
        self.paused = False
        self.pause_btn.config(text="Pause")
        self.algorithm_running = True
        self.info_text.insert(tk.END, "=== Dijkstra's Algorithm ===\n")

        distances = {self.start_pos: 0}
        came_from = {}
        priority_queue = [(0, self.start_pos)]
        visited = set()

        while priority_queue and self.algorithm_running:
            self.wait_if_paused()
            if not self.algorithm_running:
                break

            priority_queue.sort(key=lambda x: x[0])
            current_dist, current = priority_queue.pop(0)

            if current in visited:
                continue
            visited.add(current)

            self.info_text.insert(tk.END, f"Visiting {current} (dist={current_dist})\n")
            queue_state = f"Queue size: {len(priority_queue)}"
            self.queue_text.delete("1.0", tk.END)
            self.queue_text.insert(tk.END, queue_state)

            if current != self.start_pos and current != self.end_pos:
                self.update_visual(current, 4)

            if not self.is_alive():
                return
            self.root.update()
            self.root.after(self.get_animation_delay())

            if not self.is_alive():
                return

            if current == self.end_pos:
                path = self.reconstruct_path(came_from, current)
                self.info_text.insert(tk.END, f"Path found! Length: {len(path)}\n")
                self.visualize_path(path)
                self.algorithm_running = False
                return

            for neighbor, weight in self.get_neighbors(current):
                if neighbor in visited:
                    continue

                new_dist = current_dist + weight

                if new_dist < distances.get(neighbor, float("inf")):
                    distances[neighbor] = new_dist
                    came_from[neighbor] = current
                    priority_queue.append((new_dist, neighbor))

        if self.is_alive():
            self.info_text.insert(tk.END, "No path found!\n")
        self.algorithm_running = False

    def run_greedy(self):
        self.reset_path()
        self.paused = False
        self.pause_btn.config(text="Pause")
        self.algorithm_running = True
        self.info_text.insert(tk.END, "=== Greedy Best-First Search ===\n")

        open_set = [(self.heuristic(self.start_pos), self.start_pos)]
        came_from = {self.start_pos: None}
        visited = set()

        while open_set and self.algorithm_running:
            self.wait_if_paused()
            if not self.algorithm_running:
                break

            open_set.sort(key=lambda x: x[0])
            _, current = open_set.pop(0)

            if current in visited:
                continue
            visited.add(current)

            self.info_text.insert(
                tk.END, f"Visiting: {current} (h={self.heuristic(current):.1f})\n"
            )
            queue_state = f"Open Set size: {len(open_set)}"
            self.queue_text.delete("1.0", tk.END)
            self.queue_text.insert(tk.END, queue_state)

            if current != self.start_pos and current != self.end_pos:
                self.update_visual(current, 4)

            if not self.is_alive():
                return
            self.root.update()
            self.root.after(self.get_animation_delay())

            if not self.is_alive():
                return

            if current == self.end_pos:
                path = self.reconstruct_path(came_from, current)
                self.info_text.insert(tk.END, f"Path found! Length: {len(path)}\n")
                self.visualize_path(path)
                self.algorithm_running = False
                return

            neighbors = sorted(
                self.get_neighbors(current), key=lambda x: self.heuristic(x[0])
            )
            for neighbor, _ in neighbors:
                if neighbor not in visited:
                    came_from[neighbor] = current
                    if not any(n == neighbor for _, n in open_set):
                        open_set.append((self.heuristic(neighbor), neighbor))

        if self.is_alive():
            self.info_text.insert(tk.END, "No path found!\n")
        self.algorithm_running = False

    def reconstruct_path(self, came_from, current):
        path = [current]
        while current in came_from and came_from[current] is not None:
            current = came_from[current]
            path.append(current)
        return list(reversed(path))


if __name__ == "__main__":
    root = tk.Tk()
    app = GridVisualizer(root)
    root.mainloop()
