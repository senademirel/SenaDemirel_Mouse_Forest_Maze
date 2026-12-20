# Mouse's Forest Maze

A 2D maze game with a cartoon forest theme. Guide the little mouse through five forest mazes, run from the cat and collect watermelons.

- **Author:** Sena Demirel (K20240359) — individual project, no group
- **Course:** CMP142
- **Instructor:** İdrissa Adamu
- **Advisor:** Mine Tanrıverdi (K20240362)

## How to run the Python version

You only need Python 3. No extra installation is needed: the game uses only Python's own libraries (`tkinter`, `random`, `math`, `os`, `sys`, and `ctypes`/`winsound` for sound on Windows).

1. Open this folder in VS Code.
2. Open a terminal (Terminal → New Terminal).
3. Run:

```
python main.py
```

(On macOS or Linux you may need `python3 main.py`.)

## How to play

| Action | Control |
|---|---|
| Move the mouse | Arrow keys |
| Choose a mode, a level or go home | Click the buttons |
| Pause / continue | Click the pause button (bottom right) or press `P` |

- **Classic:** reach the door in the top-right corner in 5 levels. Touching a hedge or the cat costs one of your 3 lives.
- **Watermelon Hunt:** eat as many watermelons as you can in 60 seconds and beat your best score.

## Files

| File | Description |
|---|---|
| `main.py` | Python version of the game (tkinter) |
| `walls.py` | Wall data of the five mazes |
| `assets/` | Pictures used by the Python game |
| `sounds/` | Background music, tick-tock and sound effects (played on Windows) |
| `Mouse_Forest_Maze.sb3` | Scratch version — open it at https://scratch.mit.edu (File → Load from your computer) |
| `Game_Document.pdf` | Game document: rules, controls, levels, who did what |
| `Presentation.pdf` | Project presentation |
