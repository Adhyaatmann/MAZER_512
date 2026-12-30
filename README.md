# Mazer 512

A custom 512-state reinforcement-learning maze bot built from scratch in pure Python — no ML frameworks, no coordinates, no pathfinding algorithms, and only **1-step relative vision**.

It comes with **Mazer Studio**, a tiny Tkinter toolkit for drawing mazes, previewing them, and inspecting visit heatmaps after each run.

## Requirements

Only Python's standard library (`tkinter`, `random`, `pickle`) — no `pip install` needed.

*(Linux users: if `tkinter` isn't bundled with your Python install, install `python3-tk`.)*

## Files

| File | Purpose |
| :--- | :--- |
| `Mazer Studio.py` | Interactive 15×15 Tkinter editor (`Mazer Studio`) that prints a `MAZE` list when closed |
| `init_memory.py` | Creates a fresh 512-state `mazer_memory_512.bin` weight dictionary |
| `preview_maze.py` | Displays a `MAZE` list visually before running the bot |
| `MAZER 512.py` | Runs the RL bot on a pasted `MAZE`, updates `mazer_memory_512.bin`, and prints `counter` & `visits` |
| `display_results.py` | Renders a post-run heatmap showing how many times each cell was visited |
| `print_memory.py` | Dumps the current `mazer_memory_512.bin` dictionary to the terminal |

## Quick Start

1. **Initialize a fresh brain** *(run once, or whenever you want to reset training)*:
   ```bash
   python init_memory.py
   ```
   This writes `mazer_memory_512.bin` with 512 valid states.

2. **Create a maze**:
   ```bash
   python "Mazer Studio.py"
   ```
   Draw your maze, click **Save and Close**, and copy the printed `MAZE` list (`[[row, col, state], ...]`).

   *(Optional)* Paste it into `preview_maze.py` to double-check how it looks.

3. **Run Mazer 512**:
   ```bash
   python "MAZER 512.py"
   ```
   Paste the `MAZE` list and press Enter. When it finishes (or hits the 50,000-step cap), it saves the updated `mazer_memory_512.bin` and prints:
   - `counter`: number of loop steps taken
   - `visits`: per-cell visit counts in the same order as `MAZE`

4. **Visualize the run**:
   ```bash
   python display_results.py
   ```
   Paste the `MAZE` list at the `MAZE:` prompt and the `visits` list at the `visits:` prompt to see the visit heatmap.

5. **Inspect learned weights** *(optional)*:
   ```bash
   python print_memory.py
   ```

## Mazer Studio Controls

| Input | Action |
| :--- | :--- |
| **Left-click** | Toggle wall / floor |
| **Right-click** | Set starting point (`2`, blue) |
| **Middle-click** | Set goal (`3`, yellow) |
| **`Shift + W`** | Toggle wall-paint mode (`wallrunner`) — hovering over cells toggles them between wall and floor |
| **Save and Close** | Closes both windows and prints `MAZE` |

### Cell & Color Legend

| Value | Meaning | Color |
| :---: | :--- | :--- |
| `0` | Floor (unvisited / visited) | Grey / Orange (`#F6AC2C` in heatmap) |
| `1` | Wall | Red (`#B10808`) |
| `2` | Starting point | Blue (`#0B1DDE`) |
| `3` | Goal | Yellow (`#DECD0B`) |

## How Mazer 512 Works

Instead of memorizing `(row, col)` coordinates, the bot navigates strictly from its own point of view and tracks its absolute compass heading (`0=up, 1=down, 2=left, 3=right`) using a `(face, lm) -> new_face` lookup table (
