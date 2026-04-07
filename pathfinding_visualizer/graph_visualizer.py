import tkinter as tk
from tkinter import ttk
import math
from collections import deque


class GraphVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Graph Pathfinding Visualizer")
        self.root.geometry("1200x700")

        self.nodes = {}
        self.edges = []
        self.node_positions = {}
        self.node_radius = 25
        self.start_node = None
        self.end_node = None
        self.algorithm_running = False
        self.animation_speed = 800
        self.current_steps = []
        self.current_step_index = 0
        self.canvas_items = {}
        self.paused = False

        self.create_graph()
        self.create_ui()
        self.draw_graph()

    def create_graph(self):
        self.nodes = {
            0: {"x": 200, "y": 100, "label": "A"},
            1: {"x": 400, "y": 100, "label": "B"},
            2: {"x": 600, "y": 100, "label": "C"},
            3: {"x": 200, "y": 250, "label": "D"},
            4: {"x": 400, "y": 250, "label": "E"},
            5: {"x": 600, "y": 250, "label": "F"},
            6: {"x": 300, "y": 400, "label": "G"},
            7: {"x": 500, "y": 400, "label": "H"},
        }

        for node_id, node_data in self.nodes.items():
            self.node_positions[node_id] = (node_data["x"], node_data["y"])

        self.edges = [
            (0, 1, 4),
            (0, 3, 2),
            (1, 2, 3),
            (1, 4, 1),
            (2, 5, 5),
            (3, 4, 4),
            (3, 6, 3),
            (4, 5, 2),
            (4, 6, 2),
            (4, 7, 4),
            (5, 7, 3),
            (6, 7, 5),
        ]

        self.adjacency = {i: [] for i in range(8)}
        for u, v, w in self.edges:
            self.adjacency[u].append((v, w))
            self.adjacency[v].append((u, w))

    def create_ui(self):
        control_frame = ttk.Frame(self.root)
        control_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)

        row1_frame = ttk.Frame(control_frame)
        row1_frame.pack(fill=tk.X, pady=2)

        ttk.Label(row1_frame, text="Start:").pack(side=tk.LEFT, padx=5)
        self.start_var = tk.StringVar(value="A")
        start_combo = ttk.Combobox(
            row1_frame,
            textvariable=self.start_var,
            values=[chr(65 + i) for i in range(8)],
            width=5,
        )
        start_combo.pack(side=tk.LEFT, padx=5)

        ttk.Label(row1_frame, text="End:").pack(side=tk.LEFT, padx=5)
        self.end_var = tk.StringVar(value="H")
        end_combo = ttk.Combobox(
            row1_frame,
            textvariable=self.end_var,
            values=[chr(65 + i) for i in range(8)],
            width=5,
        )
        end_combo.pack(side=tk.LEFT, padx=5)

        self.reset_btn = ttk.Button(row1_frame, text="Reset", command=self.reset)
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
            speed_frame, from_=100, to=1500, orient=tk.HORIZONTAL, length=120
        )
        self.speed_scale.set(800)
        self.speed_scale.pack(side=tk.LEFT, padx=5)
        ttk.Label(speed_frame, text="(Slow)").pack(side=tk.LEFT)
        ttk.Label(speed_frame, text="(Fast)").pack(side=tk.LEFT)

        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.canvas = tk.Canvas(main_frame, bg="white", width=800, height=500)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        info_frame = ttk.Frame(main_frame)
        info_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=10)

        ttk.Label(info_frame, text="Algorithm Steps", font=("Arial", 12, "bold")).pack(
            pady=5
        )

        self.steps_text = tk.Text(info_frame, width=40, height=20, wrap=tk.WORD)
        self.steps_text.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            info_frame, text="Queue/Stack State", font=("Arial", 12, "bold")
        ).pack(pady=5)

        self.queue_text = tk.Text(info_frame, width=40, height=10, wrap=tk.WORD)
        self.queue_text.pack(fill=tk.BOTH, expand=True)

    def draw_graph(self):
        self.canvas.delete("all")
        self.canvas_items = {}

        for u, v, w in self.edges:
            x1, y1 = self.node_positions[u]
            x2, y2 = self.node_positions[v]
            self.canvas.create_line(x1, y1, x2, y2, width=2, fill="gray")

            mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
            self.canvas.create_oval(
                mid_x - 12,
                mid_y - 12,
                mid_x + 12,
                mid_y + 12,
                fill="lightyellow",
                outline="black",
            )
            self.canvas.create_text(
                mid_x, mid_y, text=str(w), font=("Arial", 9, "bold")
            )

        for node_id, node_data in self.nodes.items():
            x, y = node_data["x"], node_data["y"]
            label = node_data["label"]

            fill_color = "lightblue"
            if self.start_node == node_id:
                fill_color = "lightgreen"
            elif self.end_node == node_id:
                fill_color = "lightsalmon"

            oval = self.canvas.create_oval(
                x - self.node_radius,
                y - self.node_radius,
                x + self.node_radius,
                y + self.node_radius,
                fill=fill_color,
                outline="black",
                width=2,
            )
            self.canvas_items[node_id] = oval
            self.canvas.create_text(x, y, text=label, font=("Arial", 12, "bold"))

    def reset(self):
        self.algorithm_running = False
        self.paused = False
        self.pause_btn.config(text="Pause")
        self.current_steps = []
        self.current_step_index = 0
        self.start_node = None
        self.end_node = None
        self.steps_text.delete("1.0", tk.END)
        self.queue_text.delete("1.0", tk.END)
        self.draw_graph()

    def is_alive(self):
        try:
            return self.root.winfo_exists()
        except:
            return False

    def toggle_pause(self):
        if not self.algorithm_running or not self.is_alive():
            return
        self.paused = not self.paused
        if self.paused:
            self.pause_btn.config(text="Resume")
            self.steps_text.insert(tk.END, "\n--- PAUSED ---\n")
        else:
            self.pause_btn.config(text="Pause")
            self.steps_text.insert(tk.END, "\n--- RESUMED ---\n")

    def wait_if_paused(self):
        while self.paused and self.algorithm_running and self.is_alive():
            self.root.update()
            self.root.after(50)

    def stop_animation(self):
        self.algorithm_running = False
        self.paused = False
        self.pause_btn.config(text="Pause")

    def get_node_id(self, label):
        for nid, data in self.nodes.items():
            if data["label"] == label:
                return nid
        return None

    def heuristic(self, node):
        end_pos = self.node_positions[self.end_node]
        node_pos = self.node_positions[node]
        return math.sqrt(
            (end_pos[0] - node_pos[0]) ** 2 + (end_pos[1] - node_pos[1]) ** 2
        )

    def run_astar(self):
        self.reset()
        self.paused = False
        self.pause_btn.config(text="Pause")
        self.start_node = self.get_node_id(self.start_var.get())
        self.end_node = self.get_node_id(self.end_var.get())

        if self.start_node is None or self.end_node is None:
            return

        self.algorithm_running = True
        self.steps_text.insert(tk.END, "=== A* Algorithm ===\n")

        open_set = [(0, self.start_node)]
        came_from = {}
        g_score = {i: float("inf") for i in range(8)}
        g_score[self.start_node] = 0
        f_score = {i: float("inf") for i in range(8)}
        f_score[self.start_node] = self.heuristic(self.start_node)

        visited = set()
        step = 0

        while open_set and self.algorithm_running:
            self.wait_if_paused()
            if not self.algorithm_running or not self.is_alive():
                break

            open_set.sort(key=lambda x: x[0])
            current = open_set.pop(0)[1]

            step += 1
            self.steps_text.insert(
                tk.END, f"Step {step}: Visiting node {self.nodes[current]['label']}\n"
            )

            queue_state = f"Priority Queue: {[(self.nodes[n]['label'], round(f, 1)) for f, n in open_set[:5]]}"
            self.queue_text.delete("1.0", tk.END)
            self.queue_text.insert(tk.END, queue_state)

            self.canvas.itemconfig(self.canvas_items[current], fill="yellow")
            if not self.is_alive():
                return
            self.root.update()
            self.root.after(int(self.speed_scale.get()))

            if not self.is_alive():
                return

            if current == self.end_node:
                path = self.reconstruct_path(came_from, current)
                self.visualize_path(path)
                self.steps_text.insert(
                    tk.END,
                    f"Path found: {' -> '.join([self.nodes[n]['label'] for n in path])}\n",
                )
                return

            visited.add(current)

            for neighbor, weight in self.adjacency[current]:
                if neighbor in visited:
                    continue

                tentative_g = g_score[current] + weight

                if tentative_g < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    f_score[neighbor] = tentative_g + self.heuristic(neighbor)

                    if not any(n == neighbor for _, n in open_set):
                        open_set.append((f_score[neighbor], neighbor))

                    self.steps_text.insert(
                        tk.END,
                        f"  -> Updated {self.nodes[neighbor]['label']}: g={tentative_g}, f={f_score[neighbor]:.1f}\n",
                    )

        if self.is_alive():
            self.steps_text.insert(tk.END, "No path found!\n")

    def run_bfs(self):
        self.reset()
        self.paused = False
        self.pause_btn.config(text="Pause")
        self.start_node = self.get_node_id(self.start_var.get())
        self.end_node = self.get_node_id(self.end_var.get())

        if self.start_node is None or self.end_node is None:
            return

        self.algorithm_running = True
        self.steps_text.insert(tk.END, "=== BFS Algorithm ===\n")

        queue = deque([self.start_node])
        came_from = {self.start_node: None}
        visited = {self.start_node}
        step = 0

        while queue and self.algorithm_running:
            self.wait_if_paused()
            if not self.algorithm_running or not self.is_alive():
                break

            current = queue.popleft()

            step += 1
            self.steps_text.insert(
                tk.END, f"Step {step}: Dequeued node {self.nodes[current]['label']}\n"
            )

            queue_state = f"Queue: {[self.nodes[n]['label'] for n in queue][:10]}"
            self.queue_text.delete("1.0", tk.END)
            self.queue_text.insert(tk.END, queue_state)

            self.canvas.itemconfig(self.canvas_items[current], fill="yellow")
            if not self.is_alive():
                return
            self.root.update()
            self.root.after(int(self.speed_scale.get()))

            if not self.is_alive():
                return

            if current == self.end_node:
                path = self.reconstruct_path(came_from, current)
                self.visualize_path(path)
                self.steps_text.insert(
                    tk.END,
                    f"Path found: {' -> '.join([self.nodes[n]['label'] for n in path])}\n",
                )
                return

            for neighbor, _ in self.adjacency[current]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    came_from[neighbor] = current
                    queue.append(neighbor)
                    self.steps_text.insert(
                        tk.END, f"  -> Enqueued {self.nodes[neighbor]['label']}\n"
                    )

        if self.is_alive():
            self.steps_text.insert(tk.END, "No path found!\n")

    def run_dfs(self):
        self.reset()
        self.paused = False
        self.pause_btn.config(text="Pause")
        self.start_node = self.get_node_id(self.start_var.get())
        self.end_node = self.get_node_id(self.end_var.get())

        if self.start_node is None or self.end_node is None:
            return

        self.algorithm_running = True
        self.steps_text.insert(tk.END, "=== DFS Algorithm ===\n")

        stack = [self.start_node]
        came_from = {self.start_node: None}
        visited = {self.start_node}
        step = 0

        while stack and self.algorithm_running:
            self.wait_if_paused()
            if not self.algorithm_running or not self.is_alive():
                break

            current = stack.pop()

            step += 1
            self.steps_text.insert(
                tk.END, f"Step {step}: Popped node {self.nodes[current]['label']}\n"
            )

            stack_state = f"Stack: {[self.nodes[n]['label'] for n in stack][:10]}"
            self.queue_text.delete("1.0", tk.END)
            self.queue_text.insert(tk.END, stack_state)

            self.canvas.itemconfig(self.canvas_items[current], fill="yellow")
            if not self.is_alive():
                return
            self.root.update()
            self.root.after(int(self.speed_scale.get()))

            if not self.is_alive():
                return

            if current == self.end_node:
                path = self.reconstruct_path(came_from, current)
                self.visualize_path(path)
                self.steps_text.insert(
                    tk.END,
                    f"Path found: {' -> '.join([self.nodes[n]['label'] for n in path])}\n",
                )
                return

            neighbors = sorted(
                self.adjacency[current], key=lambda x: x[0], reverse=True
            )
            for neighbor, _ in neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)
                    came_from[neighbor] = current
                    stack.append(neighbor)
                    self.steps_text.insert(
                        tk.END, f"  -> Pushed {self.nodes[neighbor]['label']}\n"
                    )

        if self.is_alive():
            self.steps_text.insert(tk.END, "No path found!\n")

    def run_dijkstra(self):
        self.reset()
        self.paused = False
        self.pause_btn.config(text="Pause")
        self.start_node = self.get_node_id(self.start_var.get())
        self.end_node = self.get_node_id(self.end_var.get())

        if self.start_node is None or self.end_node is None:
            return

        self.algorithm_running = True
        self.steps_text.insert(tk.END, "=== Dijkstra's Algorithm ===\n")

        distances = {i: float("inf") for i in range(8)}
        distances[self.start_node] = 0
        came_from = {}

        priority_queue = [(0, self.start_node)]
        visited = set()
        step = 0

        while priority_queue and self.algorithm_running:
            self.wait_if_paused()
            if not self.algorithm_running or not self.is_alive():
                break

            priority_queue.sort(key=lambda x: x[0])
            current_dist, current = priority_queue.pop(0)

            if current in visited:
                continue

            visited.add(current)

            step += 1
            self.steps_text.insert(
                tk.END,
                f"Step {step}: Visiting {self.nodes[current]['label']} (dist={current_dist})\n",
            )

            queue_state = f"Priority Queue: {[(self.nodes[n]['label'], d) for d, n in priority_queue[:5]]}"
            self.queue_text.delete("1.0", tk.END)
            self.queue_text.insert(tk.END, queue_state)

            self.canvas.itemconfig(self.canvas_items[current], fill="yellow")
            if not self.is_alive():
                return
            self.root.update()
            self.root.after(int(self.speed_scale.get()))

            if not self.is_alive():
                return

            if current == self.end_node:
                path = self.reconstruct_path(came_from, current)
                self.visualize_path(path)
                self.steps_text.insert(
                    tk.END,
                    f"Path found: {' -> '.join([self.nodes[n]['label'] for n in path])}\n",
                )
                return

            for neighbor, weight in self.adjacency[current]:
                if neighbor in visited:
                    continue

                new_dist = current_dist + weight

                if new_dist < distances[neighbor]:
                    distances[neighbor] = new_dist
                    came_from[neighbor] = current
                    priority_queue.append((new_dist, neighbor))
                    self.steps_text.insert(
                        tk.END,
                        f"  -> Updated {self.nodes[neighbor]['label']}: distance={new_dist}\n",
                    )

        if self.is_alive():
            self.steps_text.insert(tk.END, "No path found!\n")

    def run_greedy(self):
        self.reset()
        self.paused = False
        self.pause_btn.config(text="Pause")
        self.start_node = self.get_node_id(self.start_var.get())
        self.end_node = self.get_node_id(self.end_var.get())

        if self.start_node is None or self.end_node is None:
            return

        self.algorithm_running = True
        self.steps_text.insert(tk.END, "=== Greedy Best-First Search ===\n")

        open_set = [(self.heuristic(self.start_node), self.start_node)]
        came_from = {self.start_node: None}
        visited = set()
        step = 0

        while open_set and self.algorithm_running:
            self.wait_if_paused()
            if not self.algorithm_running or not self.is_alive():
                break

            open_set.sort(key=lambda x: x[0])
            current_h, current = open_set.pop(0)

            step += 1
            self.steps_text.insert(
                tk.END,
                f"Step {step}: Visiting {self.nodes[current]['label']} (h={current_h:.1f})\n",
            )

            queue_state = f"Priority Queue: {[(self.nodes[n]['label'], round(h, 1)) for h, n in open_set[:5]]}"
            self.queue_text.delete("1.0", tk.END)
            self.queue_text.insert(tk.END, queue_state)

            self.canvas.itemconfig(self.canvas_items[current], fill="yellow")
            if not self.is_alive():
                return
            self.root.update()
            self.root.after(int(self.speed_scale.get()))

            if not self.is_alive():
                return

            if current == self.end_node:
                path = self.reconstruct_path(came_from, current)
                self.visualize_path(path)
                self.steps_text.insert(
                    tk.END,
                    f"Path found: {' -> '.join([self.nodes[n]['label'] for n in path])}\n",
                )
                return

            visited.add(current)

            neighbors = sorted(
                self.adjacency[current], key=lambda x: self.heuristic(x[0])
            )
            for neighbor, _ in neighbors:
                if neighbor not in visited:
                    came_from[neighbor] = current
                    if not any(n == neighbor for _, n in open_set):
                        open_set.append((self.heuristic(neighbor), neighbor))
                    self.steps_text.insert(
                        tk.END,
                        f"  -> Added {self.nodes[neighbor]['label']} (h={self.heuristic(neighbor):.1f})\n",
                    )

        if self.is_alive():
            self.steps_text.insert(tk.END, "No path found!\n")

    def reconstruct_path(self, came_from, current):
        path = [current]
        while current in came_from and came_from[current] is not None:
            current = came_from[current]
            path.append(current)
        return list(reversed(path))

    def visualize_path(self, path):
        for node_id in path:
            if not self.is_alive():
                return
            self.canvas.itemconfig(self.canvas_items[node_id], fill="lightgreen")
            self.root.update()
            self.root.after(200)

        for i in range(len(path) - 1):
            if not self.is_alive():
                return
            x1, y1 = self.node_positions[path[i]]
            x2, y2 = self.node_positions[path[i + 1]]
            self.canvas.create_line(x1, y1, x2, y2, width=4, fill="green", tags="path")
            self.root.update()
            self.root.after(200)


if __name__ == "__main__":
    root = tk.Tk()
    app = GraphVisualizer(root)
    root.mainloop()
