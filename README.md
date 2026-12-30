# Mazer 512

A custom 512-state reinforcement-learning maze bot built from scratch in pure Python — no ML frameworks, no coordinates, no pathfinding algorithms, and only **1-step relative vision**.

It comes with **Mazer Studio**, a tiny Tkinter toolkit for drawing mazes, previewing them, and inspecting visit heatmaps after each run.

## Requirements

Only Python's standard library (`tkinter`, `random`, `pickle`) — no `pip install` needed.

*(Linux users: if `tkinter` isn't bundled with your Python install, install `python3-tk`.)*

## Files

| File | Purpose |
| :--- | :--- |
| `maze_maker.py` | Interactive 15×15 Tkinter editor (`Mazer Studio`) that prints a `MAZE` list when closed |
| `init_memory.py` | Creates a fresh 512-state `mazer_memory_512.bin` weight dictionary |
| `preview_maze.py` | Displays a `MAZE` list visually before running the bot |
| `mazer_512.py` | Runs the RL bot on a pasted `MAZE`, updates `mazer_memory_512.bin`, and prints `counter` & `visits` |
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
   python maze_maker.py
   ```
   Draw your maze, click **Save and Close**, and copy the printed `MAZE` list (`[[row, col, state], ...]`).

   *(Optional)* Paste it into `preview_maze.py` to double-check how it looks.

3. **Run Mazer 512**:
   ```bash
   python mazer_512.py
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

Instead of memorizing `(row, col)` coordinates, the bot navigates strictly from its own point of view and tracks its absolute compass heading (`0=up, 1=down, 2=left, 3=right`) using a `(face, lm) -> new_face` lookup table (`HorrorsBeyondYourComprehension`).

### The 512-State Space

Every state is a 9-element tuple:

```text
(lm, ts, ls, u, l, r, lu, ll, lr)
```

- `lm`: last move relative to previous heading (`0`=forward, `1`=back, `2`=left, `3`=right)
- `ts`: is the current tile new? (`0`=old, `1`=new)
- `ls`: was the previous tile new? (`0`=old, `1`=new)
- `u, l, r`: walls immediately ahead, left, and right (`0`=open, `1`=wall)
- `lu, ll, lr`: walls ahead, left, and right on the previous tile

Because the bot can never move through a wall or step backward onto a brand-new tile, impossible combinations are pruned out of the 1,024 raw tuples (`4 × 2⁸`):

```python
not((lm==0 and lu) or (lm==2 and ll) or (lm==3 and lr)) and not(lm==1 and ts)
```

That leaves exactly **512** reachable states. Each maps to 4 action weights `[forward, back, left, right]`, initialized to `[1-u, 1, 1-l, 1-r]` (the tile behind you is always open in relative view).

### Learning & Symmetry Mirroring

Moves are sampled probabilistically with `random.choices` using the current state's weights. Whenever a move steps onto an **unvisited** cell:

1. The chosen action's weight increases by `+0.5`.
2. Its **left ↔ right mirror** `(mirrored_state, mirrored_move)` also increases by `+0.5` — except when both the room and the chosen move are unchanged by mirroring (`forward` or `back` in a symmetric room), avoiding double-rewarding the same slot.

```python
mirrored = (lm if lm in (0, 1) else 5 - lm, ts, ls, u, r, l, lu, lr, ll)
```

## Early 15×15 Test Runs

Initial single-run step counts across 4 different 15×15 layouts (all well under the `50000` step cap):

| Maze | Steps (`counter`) |
| :--- | :---: |
| Original custom maze (loops + alcove goal) | `442` |
| Classic perfect maze (1-tile corridors, dead ends) | `2673` |
| Loopy cross-quadrants (4-way center spawn) | `723` |
| Outer ring & pillar vault (central guarded goal) | `591` |

## Known Limitations & Future Ideas

- **Dead-end bounce:** With binary `ts` (old vs. new), leaving a dead end into an already-visited hallway rarely hits a fresh tile immediately, so dead ends can temporarily trap the bot in back-and-forth loops.
- **Uncapped weights:** Weights accumulate with `+= 0.5` indefinitely; adding a weight cap, decay, or dead-end penalty is on the radar.
- **Statistical benchmarking:** Comparing frozen trained weights against a fresh blank dictionary over multi-run batches (mean/median) instead of single runs.
- **Not true goal-seeking yet:** Rewards discovery of new tiles rather than shortest paths to the goal.
