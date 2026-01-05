import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import random
import time

class Minesweeper:
    def __init__(self, root, width=10, height=10, mines=10, difficulty='Beginner'):
        self.root = root
        self.width = width
        self.height = height
        self.mines = mines
        self.difficulty = difficulty
        self.grid = [[0 for _ in range(width)] for _ in range(height)]
        self.revealed = [[False for _ in range(width)] for _ in range(height)]
        self.flagged = [[False for _ in range(width)] for _ in range(height)]
        self.flag_count = 0
        self.first_click = True
        self.game_over = False
        self.start_time = None
        self.timer_running = False
        self.move_history = []  # For undo in casual mode

        # Cross-platform compatible background color
        self.default_bg = 'lightgray'  # Replaces SystemButtonFace
        self.button_colors = {
            1: 'blue',
            2: 'green',
            3: 'red',
            4: 'purple',
            5: 'maroon',
            6: 'turquoise',
            7: 'black',
            8: 'gray'
        }

        self.setup_ui()
        self.place_mines(postpone=True)

    def setup_ui(self):
        self.frame = tk.Frame(self.root, bg='lightgray')
        self.frame.pack(padx=10, pady=10)

        # Top control panel
        self.control_frame = tk.Frame(self.frame, bg='lightgray')
        self.control_frame.grid(row=0, column=0, columnspan=self.width, pady=(0, 10))

        # Mine counter
        self.mine_counter_label = tk.Label(
            self.control_frame, text=f"Mines: {self.mines - self.flag_count}", 
            font=("Courier", 12, "bold"), bg='black', fg='red', width=10
        )
        self.mine_counter_label.pack(side=tk.LEFT, padx=5)

        # Timer
        self.timer_label = tk.Label(
            self.control_frame, text="Time: 0", 
            font=("Courier", 12, "bold"), bg='black', fg='red', width=10
        )
        self.timer_label.pack(side=tk.RIGHT, padx=5)

        # Game board
        self.buttons = []
        for y in range(self.height):
            row = []
            for x in range(self.width):
                btn = tk.Button(
                    self.frame, width=2, height=1, font=("Courier", 10, "bold"),
                    bg=self.default_bg, relief="raised"
                )
                btn.bind('<Button-1>', lambda e, x=x, y=y: self.left_click(x, y))
                btn.bind('<Button-3>', lambda e, x=x, y=y: self.right_click(x, y))
                btn.grid(row=y+1, column=x, padx=1, pady=1)
                row.append(btn)
            self.buttons.append(row)

        # Bind keyboard 'z' for undo (casual mode only)
        if self.is_casual_mode():
            self.root.bind('<z>', lambda e: self.undo_move())

    def is_casual_mode(self):
        return self.difficulty == 'Beginner' or self.difficulty == 'Intermediate'

    def place_mines(self, postpone=False, x_click=None, y_click=None):
        mines_placed = 0
        positions = list(range(self.width * self.height))

        # If first click, ensure safe start
        if postpone and x_click is not None and y_click is not None:
            safe_index = y_click * self.width + x_click
            positions.remove(safe_index)

        while mines_placed < self.mines:
            idx = random.choice(positions)
            positions.remove(idx)
            x = idx % self.width
            y = idx // self.width
            self.grid[y][x] = -1  # -1 means mine
            mines_placed += 1

        # Update numbers
        for y in range(self.height):
            for x in range(self.width):
                if self.grid[y][x] != -1:
                    count = 0
                    for dy in [-1, 0, 1]:
                        for dx in [-1, 0, 1]:
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < self.width and 0 <= ny < self.height and self.grid[ny][nx] == -1:
                                count += 1
                    self.grid[y][x] = count

    def left_click(self, x, y):
        if self.game_over or self.revealed[y][x] or self.flagged[y][x]:
            return

        if self.first_click:
            self.first_click = False
            self.place_mines(postpone=True, x_click=x, y_click=y)
            self.start_timer()

        self.reveal(x, y)

    def reveal(self, x, y):
        if self.revealed[y][x] or self.flagged[y][x] or self.game_over:
            return

        # Record move for undo
        if self.is_casual_mode():
            self.move_history.append(('reveal', x, y))

        self.revealed[y][x] = True
        btn = self.buttons[y][x]
        value = self.grid[y][x]

        if value == -1:
            btn.config(text='*', bg='red', fg='black')
            self.game_over_loss()
            return

        btn.config(relief="sunken", bg="white")
        if value > 0:
            btn.config(text=str(value), fg=self.button_colors.get(value, 'black'))
        else:
            # Cascade empty cells
            for dy in [-1, 0, 1]:
                for dx in [-1, 0, 1]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.width and 0 <= ny < self.height:
                        self.reveal(nx, ny)

        self.check_win()

    def right_click(self, x, y):
        if self.game_over or self.revealed[y][x]:
            return

        btn = self.buttons[y][x]

        # Cycle: Unflagged -> Flag -> Question -> Unflagged
        if not self.flagged[y][x]:
            if self.flag_count >= self.mines:
                return  # Cannot place more flags than mines
            self.flagged[y][x] = True
            btn.config(text='🚩', fg='red')
            self.flag_count += 1
            if self.is_casual_mode():
                self.move_history.append(('flag', x, y))
        elif self.flagged[y][x]:
            self.flagged[y][x] = False
            btn.config(text='?')
            self.flag_count -= 1
            if self.is_casual_mode():
                self.move_history.append(('unflag', x, y))
        else:
            btn.config(text='')
            # No history for '?' state

        self.update_mine_counter()

    def chord(self, x, y):
        if not self.revealed[y][x] or self.grid[y][x] == 0:
            return

        # Count adjacent flagged cells
        flag_count = 0
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height and self.flagged[ny][nx]:
                    flag_count += 1

        # Only trigger if flag count matches the number
        if flag_count == self.grid[y][x]:
            for dy in [-1, 0, 1]:
                for dx in [-1, 0, 1]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.width and 0 <= ny < self.height:
                        if not self.revealed[ny][nx] and not self.flagged[ny][nx]:
                            self.reveal(nx, ny)

    def update_mine_counter(self):
        remaining = max(0, self.mines - self.flag_count)
        self.mine_counter_label.config(text=f"Mines: {remaining}")

    def start_timer(self):
        if not self.timer_running:
            self.start_time = time.time()
            self.timer_running = True
            self.update_timer()

    def update_timer(self):
        if self.timer_running and not self.game_over:
            elapsed = int(time.time() - self.start_time)
            self.timer_label.config(text=f"Time: {elapsed}")
            self.root.after(1000, self.update_timer)

    def stop_timer(self):
        self.timer_running = False

    def check_win(self):
        for y in range(self.height):
            for x in range(self.width):
                if not self.revealed[y][x] and self.grid[y][x] != -1:
                    return
        self.game_over_win()

    def game_over_loss(self):
        self.game_over = True
        self.stop_timer()
        for y in range(self.height):
            for x in range(self.width):
                if self.grid[y][x] == -1:
                    if not self.flagged[y][x]:
                        self.buttons[y][x].config(text='*', bg='orange')
        messagebox.showinfo("Game Over", "You hit a mine!")

    def game_over_win(self):
        self.game_over = True
        self.stop_timer()
        messagebox.showinfo("Congratulations!", f"You won! Time: {int(time.time() - self.start_time)}s")

    def undo_move(self):
        if not self.is_casual_mode() or not self.move_history or self.game_over:
            return

        last_move = self.move_history.pop()
        action, x, y = last_move
        btn = self.buttons[y][x]

        if action == 'reveal':
            self.revealed[y][x] = False
            btn.config(text='', bg=self.default_bg, relief='raised', fg='black')
        elif action == 'flag':
            self.flagged[y][x] = False
            self.flag_count -= 1
            btn.config(text='')
            self.update_mine_counter()
        elif action == 'unflag':
            self.flagged[y][x] = True
            self.flag_count += 1
            btn.config(text='🚩', fg='red')
            self.update_mine_counter()


class MinesweeperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Minesweeper")
        self.root.configure(bg='lightgray')
        self.game = None
        self.create_menu()

    def create_menu(self):
        menu_bar = tk.Menu(self.root)
        self.root.config(menu=menu_bar)

        game_menu = tk.Menu(menu_bar, tearoff=0)
        menu_bar.add_cascade(label="Game", menu=game_menu)
        game_menu.add_command(label="New Game", command=self.start_new_game)
        game_menu.add_separator()
        game_menu.add_command(label="Beginner", command=lambda: self.set_difficulty('Beginner'))
        game_menu.add_command(label="Intermediate", command=lambda: self.set_difficulty('Intermediate'))
        game_menu.add_command(label="Expert", command=lambda: self.set_difficulty('Expert'))
        game_menu.add_command(label="Custom...", command=self.custom_difficulty)
        game_menu.add_separator()
        game_menu.add_command(label="Exit", command=self.root.quit)

        # Difficulty settings
        self.difficulty_settings = {
            'Beginner': (9, 9, 10),
            'Intermediate': (16, 16, 40),
            'Expert': (16, 30, 99)
        }

        # Start default game
        self.set_difficulty('Beginner')

    def set_difficulty(self, level):
        if level in self.difficulty_settings:
            w, h, m = self.difficulty_settings[level]
            self.start_game(w, h, m, level)

    def custom_difficulty(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Custom Difficulty")
        dialog.geometry("300x200")
        dialog.configure(bg='lightgray')
        dialog.resizable(False, False)

        tk.Label(dialog, text="Width:", bg='lightgray').pack(pady=5)
        width_entry = tk.Entry(dialog)
        width_entry.pack(pady=5)

        tk.Label(dialog, text="Height:", bg='lightgray').pack(pady=5)
        height_entry = tk.Entry(dialog)
        height_entry.pack(pady=5)

        tk.Label(dialog, text="Mines:", bg='lightgray').pack(pady=5)
        mines_entry = tk.Entry(dialog)
        mines_entry.pack(pady=5)

        def apply():
            try:
                w = int(width_entry.get())
                h = int(height_entry.get())
                m = int(mines_entry.get())
                if w < 1 or h < 1 or m < 1 or m >= w * h:
                    raise ValueError
                self.start_game(w, h, m, 'Custom')
                dialog.destroy()
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter valid positive numbers.\\nMines must be less than total tiles.")

        tk.Button(dialog, text="Apply", command=apply).pack(pady=10)

    def start_new_game(self):
        if self.game:
            self.game.frame.destroy()
            self.root.unbind('<z>')
        self.start_game(*self.difficulty_settings[self.game.difficulty], self.game.difficulty) if self.game else self.set_difficulty('Beginner')

    def start_game(self, width, height, mines, difficulty):
        if self.game:
            self.game.frame.destroy()
            self.root.unbind('<z>')
        self.game = Minesweeper(self.root, width, height, mines, difficulty)


if __name__ == "__main__":
    root = tk.Tk()
    app = MinesweeperApp(root)
    root.mainloop()