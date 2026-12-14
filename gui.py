
import tkinter as tk
from tkinter import ttk, messagebox
import json
import sys
from pathlib import Path
from datetime import datetime

from main import TowerOfHanoi


# Game history file location
if getattr(sys, "frozen", False):
    HISTORY_FILE = Path(sys.executable).with_name(
        "game_history.json"
    )
else:
    HISTORY_FILE = Path(__file__).with_name(
        "game_history.json"
    )


# Application colors
BG = "#0f172a"
PANEL = "#1e293b"
PURPLE = "#7c3aed"
TEXT = "#f8fafc"
MUTED = "#94a3b8"

DISK_COLORS = [
    "#38bdf8",
    "#2dd4bf",
    "#fbbf24",
    "#a78bfa",
    "#f472b6",
    "#fb7185"
]

LEVELS = {
    "Easy - 3 Disks": 3,
    "Medium - 4 Disks": 4,
    "Hard - 5 Disks": 5,
    "Expert - 6 Disks": 6
}


# Application window
root = tk.Tk()
root.title("Tower of Hanoi Educational Game")
root.geometry("1000x760")
root.minsize(800, 650)
root.configure(bg=BG)


# Game variables
game = TowerOfHanoi(3)

selected_tower = None
auto_running = False
auto_job = None
auto_moves = []
auto_index = 0
assisted = False
result_saved = False

difficulty_var = tk.StringVar(
    value="Easy - 3 Disks"
)

moves_var = tk.StringVar(value="0")
minimum_var = tk.StringVar(value="7")
timer_var = tk.StringVar(value="00:00")

message_var = tk.StringVar(
    value="Select your starting tower."
)

speed_var = tk.IntVar(value=500)


# Load game history
def load_history():

    if HISTORY_FILE.exists():

        with open(
            HISTORY_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            records = json.load(file)

            if not isinstance(records, list):
                raise ValueError("Invalid history file.")

            return records

    return []


# Save completed game
def save_history():

    global result_saved

    if result_saved:
        return

    try:

        records = load_history()

        records.append({
            "date": datetime.now().strftime(
                "%Y-%m-%d %H:%M"
            ),
            "disks": game.disks,
            "moves": game.move_count,
            "minimum_moves": game.get_minimum_moves(),
            "time": round(
                game.get_elapsed_time(), 2
            ),
            "mode": (
                "Assisted" if assisted else "Manual"
            )
        })

        temp_file = HISTORY_FILE.with_suffix(".tmp")

        with open(
            temp_file,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(records, file, indent=4)

        temp_file.replace(HISTORY_FILE)

        result_saved = True

    except (OSError, ValueError):

        messagebox.showerror(
            "Error",
            "Unable to save game history."
        )


# Update game statistics
def update_statistics():

    moves_var.set(str(game.move_count))

    minimum_var.set(
        str(game.get_minimum_moves())
    )


# Update game timer
def update_timer():

    seconds = int(game.get_elapsed_time())

    minutes = seconds // 60
    remaining = seconds % 60

    timer_var.set(
        f"{minutes:02d}:{remaining:02d}"
    )

    root.after(200, update_timer)


# Draw graphical towers
def draw_towers(event=None):

    canvas.delete("all")

    width = max(canvas.winfo_width(), 600)
    height = max(canvas.winfo_height(), 240)

    section_width = width / 3
    base_y = height - 50

    disk_height = min(
        32,
        (base_y - 30) / 6
    )

    for index, tower in enumerate(
        ["A", "B", "C"]
    ):

        center_x = (
            section_width * index
            + section_width / 2
        )

        # Highlight selected tower
        if selected_tower == tower:
            color = "#312e81"
            outline = "#a78bfa"
        else:
            color = PANEL
            outline = "#334155"

        canvas.create_rectangle(
            center_x - section_width / 2 + 10,
            10,
            center_x + section_width / 2 - 10,
            height - 10,
            fill=color,
            outline=outline,
            width=2
        )

        # Tower pole
        canvas.create_rectangle(
            center_x - 5,
            25,
            center_x + 5,
            base_y,
            fill="#64748b",
            outline=""
        )

        # Tower base
        canvas.create_rectangle(
            center_x - section_width * 0.4,
            base_y,
            center_x + section_width * 0.4,
            base_y + 10,
            fill="#94a3b8",
            outline=""
        )

        # Draw disks
        for position, disk in enumerate(
            game.towers[tower]
        ):

            disk_width = (
                section_width
                * (0.25 + 0.55 * disk / 6)
            )

            y = (
                base_y
                - (position + 1) * disk_height
            )

            canvas.create_rectangle(
                center_x - disk_width / 2,
                y,
                center_x + disk_width / 2,
                y + disk_height - 3,
                fill=DISK_COLORS[disk - 1],
                outline=BG,
                width=2
            )

            canvas.create_text(
                center_x,
                y + (disk_height - 3) / 2,
                text=str(disk),
                fill=BG,
                font=("Arial", 12, "bold")
            )

        # Tower label
        canvas.create_text(
            center_x,
            height - 22,
            text=f"TOWER {tower}",
            font=("Arial", 12, "bold"),
            fill=TEXT
        )


# Handle winning condition
def finish_game():

    if game.move_count == game.get_minimum_moves():
        result = "Perfect solution!"
    else:
        result = "Congratulations! Puzzle solved!"

    if assisted:
        result = "Automatic / assisted solution completed!"

    message_var.set(result)

    save_history()

    messagebox.showinfo(
        "Game Completed",
        f"{result}\n\n"
        f"Disks: {game.disks}\n"
        f"Total Moves: {game.move_count}\n"
        f"Minimum Moves: "
        f"{game.get_minimum_moves()}\n"
        f"Time: {game.get_elapsed_time():.2f} seconds"
    )


# Handle manual tower selection
def select_tower(tower):

    global selected_tower

    if auto_running:
        return

    if game.is_solved():

        message_var.set(
            "Game completed. Start a new game."
        )

        return

    # Choose source tower
    if selected_tower is None:

        if not game.towers[tower]:

            message_var.set(
                "This tower is empty!"
            )

            return

        selected_tower = tower

        message_var.set(
            f"Tower {tower} selected. "
            "Choose destination."
        )

    # Cancel selection
    elif selected_tower == tower:

        selected_tower = None

        message_var.set(
            "Selection cancelled."
        )

    # Move disk to destination
    else:

        source = selected_tower
        selected_tower = None

        if game.move_disk(source, tower):

            message_var.set(
                f"Moved disk from {source} to {tower}."
            )

        else:

            message_var.set(
                "Invalid move! A larger disk cannot "
                "be placed on a smaller disk."
            )

    draw_towers()
    update_statistics()

    if game.is_solved():
        finish_game()


# Click directly on graphical tower
def canvas_click(event):

    width = max(canvas.winfo_width(), 600)

    index = min(
        2,
        int(event.x / (width / 3))
    )

    select_tower(["A", "B", "C"][index])


# Cancel automatic solver
def stop_solver():

    global auto_running, auto_job

    auto_running = False

    if auto_job is not None:

        root.after_cancel(auto_job)
        auto_job = None

    auto_button.configure(state="normal")
    stop_button.configure(state="disabled")

    if not game.is_solved():

        message_var.set(
            "Solver stopped. You can continue manually."
        )


# Reset game
def reset_game():

    global selected_tower
    global assisted, result_saved

    stop_solver()

    disks = LEVELS[difficulty_var.get()]

    game.reset(disks)

    selected_tower = None
    assisted = False
    result_saved = False

    timer_var.set("00:00")

    message_var.set(
        "Select your starting tower."
    )

    update_statistics()
    draw_towers()


# Automatic solver animation
def solver_step():

    global auto_index, auto_job

    auto_job = None

    if not auto_running:
        return

    if auto_index >= len(auto_moves):

        stop_solver()

        if game.is_solved():
            finish_game()

        return

    source, destination = auto_moves[auto_index]

    if not game.move_disk(source, destination):

        stop_solver()

        message_var.set(
            "Solver stopped: invalid move."
        )

        return

    auto_index += 1

    message_var.set(
        f"Auto Solver: Move {auto_index} "
        f"from {source} to {destination}"
    )

    update_statistics()
    draw_towers()

    if game.is_solved():

        stop_solver()
        finish_game()

    else:

        auto_job = root.after(
            speed_var.get(),
            solver_step
        )


# Start automatic solver
def start_solver():

    global auto_running
    global auto_moves, auto_index, assisted

    if auto_running:
        return

    if game.move_count > 0 and not game.is_solved():

        confirm = messagebox.askyesno(
            "Start Auto Solver",
            "The solver will restart the puzzle. Continue?"
        )

        if not confirm:
            return

    reset_game()

    assisted = True

    auto_moves = game.get_solution()
    auto_index = 0

    auto_running = True

    auto_button.configure(state="disabled")
    stop_button.configure(state="normal")

    message_var.set(
        "Recursive algorithm is solving the puzzle..."
    )

    solver_step()


# Display game rules
def show_rules():

    messagebox.showinfo(
        "Game Rules",
        "TOWER OF HANOI\n\n"
        "1. Move one disk at a time.\n"
        "2. Only move the top disk.\n"
        "3. Never place a larger disk on a smaller disk.\n"
        "4. Move all disks from Tower A to Tower C.\n\n"
        "Minimum Moves = 2^n - 1\n\n"
        "Click a source tower, then click "
        "the destination tower."
    )


# Display game history
def show_history():

    try:

        records = load_history()

    except (OSError, ValueError):

        messagebox.showerror(
            "Error",
            "Unable to load game history."
        )

        return

    window = tk.Toplevel(root)

    window.title("Game History")
    window.geometry("850x450")
    window.configure(bg=BG)

    tk.Label(
        window,
        text="GAME HISTORY",
        font=("Arial", 20, "bold"),
        bg=BG,
        fg=TEXT
    ).pack(pady=15)

    frame = ttk.Frame(window)

    frame.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=10
    )

    columns = (
        "Date",
        "Disks",
        "Moves",
        "Minimum",
        "Time",
        "Mode"
    )

    history_table = ttk.Treeview(
        frame,
        columns=columns,
        show="headings"
    )

    widths = [160, 65, 65, 80, 100, 100]

    for column, width in zip(
        columns, widths
    ):

        history_table.heading(
            column,
            text=column
        )

        history_table.column(
            column,
            width=width,
            anchor="center"
        )

    scrollbar = ttk.Scrollbar(
        frame,
        orient="vertical",
        command=history_table.yview
    )

    history_table.configure(
        yscrollcommand=scrollbar.set
    )

    scrollbar.pack(side="right", fill="y")

    history_table.pack(
        fill="both",
        expand=True
    )

    for record in reversed(records):

        if not isinstance(record, dict):
            continue

        history_table.insert(
            "",
            "end",
            values=(
                record.get("date", ""),
                record.get("disks", ""),
                record.get("moves", ""),
                record.get("minimum_moves", ""),
                str(record.get("time", "")) + " sec",
                record.get("mode", "")
            )
        )

    ttk.Button(
        window,
        text="Close",
        command=window.destroy
    ).pack(pady=10)


# Application header
header = tk.Frame(root, bg="#312e81")
header.pack(fill="x")

tk.Label(
    header,
    text="TOWER OF HANOI",
    font=("Arial", 27, "bold"),
    bg="#312e81",
    fg=TEXT
).pack(pady=(12, 3))

tk.Label(
    header,
    text="THINK  |  MOVE  |  SOLVE",
    font=("Arial", 11),
    bg="#312e81",
    fg="#c7d2fe"
).pack(pady=(0, 12))


# Difficulty selection
settings = tk.Frame(root, bg=BG)
settings.pack(fill="x", padx=20, pady=10)

tk.Label(
    settings,
    text="Difficulty Level:",
    bg=BG,
    fg=TEXT,
    font=("Arial", 11)
).pack(side="left", padx=5)

difficulty_box = ttk.Combobox(
    settings,
    textvariable=difficulty_var,
    values=list(LEVELS.keys()),
    state="readonly",
    width=22
)

difficulty_box.pack(side="left", padx=5)

difficulty_box.bind(
    "<<ComboboxSelected>>",
    lambda event: reset_game()
)

tk.Label(
    settings,
    text="Solver Delay (ms):",
    bg=BG,
    fg=TEXT
).pack(side="left", padx=(20, 5))

speed_slider = tk.Scale(
    settings,
    from_=100,
    to=1500,
    resolution=100,
    variable=speed_var,
    orient="horizontal",
    length=160,
    bg=BG,
    fg=TEXT,
    highlightthickness=0
)

speed_slider.pack(side="left")


# Statistics cards
statistics = tk.Frame(root, bg=BG)

statistics.pack(
    fill="x",
    padx=20,
    pady=5
)


def create_card(title, variable):

    card = tk.Frame(
        statistics,
        bg=PANEL,
        padx=10,
        pady=8
    )

    card.pack(
        side="left",
        fill="both",
        expand=True,
        padx=5
    )

    tk.Label(
        card,
        text=title,
        bg=PANEL,
        fg=MUTED,
        font=("Arial", 10)
    ).pack()

    tk.Label(
        card,
        textvariable=variable,
        bg=PANEL,
        fg="#c4b5fd",
        font=("Arial", 23, "bold")
    ).pack(pady=3)


create_card("YOUR MOVES", moves_var)
create_card("MINIMUM MOVES", minimum_var)
create_card("GAME TIMER", timer_var)


# Graphical game area
canvas = tk.Canvas(
    root,
    bg=BG,
    highlightthickness=0,
    height=280
)

canvas.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=5
)

canvas.bind("<Configure>", draw_towers)
canvas.bind("<Button-1>", canvas_click)


# Tower selection buttons
tower_buttons = tk.Frame(root, bg=BG)

tower_buttons.pack(
    fill="x",
    padx=20,
    pady=5
)

for tower in ["A", "B", "C"]:

    tk.Button(
        tower_buttons,
        text=f"SELECT TOWER {tower}",
        command=lambda t=tower: select_tower(t),
        bg=PURPLE,
        fg=TEXT,
        font=("Arial", 11, "bold"),
        relief="flat"
    ).pack(
        side="left",
        fill="x",
        expand=True,
        padx=5,
        ipady=7
    )


# Status message
tk.Label(
    root,
    textvariable=message_var,
    bg=BG,
    fg="#c4b5fd",
    font=("Arial", 11),
    wraplength=750
).pack(pady=10)


# Game control buttons
controls = tk.Frame(root, bg=BG)

controls.pack(
    fill="x",
    padx=20,
    pady=5
)


def control_button(text, command, color):

    button = tk.Button(
        controls,
        text=text,
        command=command,
        bg=color,
        fg=TEXT,
        font=("Arial", 10, "bold"),
        relief="flat"
    )

    button.pack(
        side="left",
        fill="x",
        expand=True,
        padx=4,
        ipady=7
    )

    return button


control_button(
    "NEW / RESET GAME",
    reset_game,
    "#4f46e5"
)

auto_button = control_button(
    "AUTO SOLVE",
    start_solver,
    "#059669"
)

stop_button = control_button(
    "STOP SOLVER",
    stop_solver,
    "#dc2626"
)

stop_button.configure(state="disabled")

control_button(
    "GAME HISTORY",
    show_history,
    "#334155"
)

control_button(
    "GAME RULES",
    show_rules,
    "#334155"
)


# Footer
tk.Label(
    root,
    text="Tower of Hanoi Educational Game | Version 1.0",
    bg=BG,
    fg=MUTED,
    font=("Arial", 10)
).pack(pady=10)


# Initial setup
update_statistics()
update_timer()

root.after_idle(draw_towers)

# Run application
root.mainloop()

