# Mazer 512

A custom 512-state reinforcement-learning maze bot built from scratch in pure Python — no ML frameworks, no coordinates, no pathfinding algorithms, and only **1-step relative vision**.

It comes with **Mazer Studio**, a tiny Tkinter toolkit for drawing mazes, previewing them, and inspecting visit heatmaps after each run.

## Requirements

Only Python's standard library (`tkinter`, `random`, `pickle`) — no `pip install` needed.

*(Linux users: if `tkinter` isn't bundled with your Python install, install `python3-tk`.)*

## Files

| File | Purpose |
| :--- | :--- |
| `Mazer Studio.py` | Interactive Tkinter editor (`Mazer Studio`) that prints a `MAZE` list when closed |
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

   Mazes don't have to be 15x15, change the variables `rows` and `columns` to edit maze size.

   *(Optional)* Paste it into `preview_maze.py` to double-check how it looks.

4. **Run Mazer 512**:
   ```bash
   python "MAZER 512.py"
   ```
   Paste the `MAZE` list and press Enter. When it finishes (or hits the 50,000-step cap), it saves the updated `mazer_memory_512.bin` and prints:
   - `counter`: number of loop steps taken
   - `visits`: per-cell visit counts in the same order as `MAZE`

5. **Visualize the run**:
   ```bash
   python display_results.py
   ```
   Paste the `MAZE` list at the `MAZE:` prompt and the `visits` list at the `visits:` prompt to see the visit heatmap.

6. **Inspect learned weights** *(optional)*:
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
| 1. Original custom maze (loops + alcove goal) | `442` |
| 2. Classic perfect maze (1-tile corridors, dead ends) | `2673` |
| 3. Loopy cross-quadrants (4-way center spawn) | `723` |
| 4. Outer ring & pillar vault (central guarded goal) | `591` |

## Example Mazes

Expand any dropdown below and copy the single-line list straight into `input()` for `MAZER 512.py`, `preview_maze.py`, or `display_results.py` (no `MAZE=` prefix needed).

Use `preview_maze.py` to see each maze visualized.

### 1. Original Custom Maze *(loops + alcove goal)*

Spawn starts at `(1, 1)` forced east (`lm = 3`), with open rooms, loops, and the goal tucked inside a detached H-shaped wall island at `(9, 11)`. *(Contains 9 unreachable floor cells due to diagonal-only corners: `(1, 13)`, `(9, 9)`, and the 7-cell pocket around `(2–4, 9–12)`.)*

<details>
<summary>Copy <code>MAZE</code> list</summary>

```python
[[0,0,1],[0,1,1],[0,2,1],[0,3,1],[0,4,1],[0,5,1],[0,6,1],[0,7,1],[0,8,1],[0,9,1],[0,10,1],[0,11,1],[0,12,1],[0,13,1],[0,14,1],[1,0,1],[1,1,2],[1,2,0],[1,3,1],[1,4,1],[1,5,1],[1,6,0],[1,7,0],[1,8,1],[1,9,1],[1,10,1],[1,11,1],[1,12,1],[1,13,0],[1,14,1],[2,0,1],[2,1,1],[2,2,0],[2,3,0],[2,4,1],[2,5,0],[2,6,0],[2,7,0],[2,8,1],[2,9,0],[2,10,0],[2,11,0],[2,12,1],[2,13,1],[2,14,1],[3,0,1],[3,1,1],[3,2,0],[3,3,0],[3,4,0],[3,5,0],[3,6,0],[3,7,1],[3,8,0],[3,9,1],[3,10,0],[3,11,0],[3,12,0],[3,13,1],[3,14,1],[4,0,1],[4,1,0],[4,2,0],[4,3,0],[4,4,1],[4,5,0],[4,6,1],[4,7,1],[4,8,0],[4,9,0],[4,10,1],[4,11,0],[4,12,1],[4,13,0],[4,14,1],[5,0,1],[5,1,1],[5,2,0],[5,3,0],[5,4,0],[5,5,0],[5,6,0],[5,7,0],[5,8,0],[5,9,0],[5,10,1],[5,11,1],[5,12,0],[5,13,0],[5,14,1],[6,0,1],[6,1,1],[6,2,0],[6,3,1],[6,4,0],[6,5,1],[6,6,0],[6,7,0],[6,8,1],[6,9,1],[6,10,1],[6,11,1],[6,12,0],[6,13,0],[6,14,1],[7,0,1],[7,1,0],[7,2,0],[7,3,1],[7,4,0],[7,5,1],[7,6,0],[7,7,1],[7,8,0],[7,9,0],[7,10,0],[7,11,0],[7,12,0],[7,13,0],[7,14,1],[8,0,1],[8,1,0],[8,2,0],[8,3,0],[8,4,1],[8,5,0],[8,6,0],[8,7,1],[8,8,0],[8,9,1],[8,10,1],[8,11,1],[8,12,1],[8,13,0],[8,14,1],[9,0,1],[9,1,0],[9,2,1],[9,3,0],[9,4,0],[9,5,1],[9,6,0],[9,7,1],[9,8,1],[9,9,0],[9,10,1],[9,11,3],[9,12,0],[9,13,0],[9,14,1],[10,0,1],[10,1,0],[10,2,1],[10,3,0],[10,4,0],[10,5,1],[10,6,0],[10,7,0],[10,8,0],[10,9,1],[10,10,1],[10,11,1],[10,12,1],[10,13,0],[10,14,1],[11,0,1],[11,1,0],[11,2,0],[11,3,1],[11,4,1],[11,5,1],[11,6,0],[11,7,1],[11,8,0],[11,9,0],[11,10,0],[11,11,1],[11,12,0],[11,13,0],[11,14,1],[12,0,1],[12,1,0],[12,2,0],[12,3,0],[12,4,0],[12,5,1],[12,6,1],[12,7,0],[12,8,0],[12,9,0],[12,10,0],[12,11,0],[12,12,0],[12,13,0],[12,14,1],[13,0,1],[13,1,0],[13,2,0],[13,3,0],[13,4,0],[13,5,0],[13,6,0],[13,7,0],[13,8,0],[13,9,0],[13,10,1],[13,11,0],[13,12,0],[13,13,1],[13,14,1],[14,0,1],[14,1,1],[14,2,1],[14,3,1],[14,4,1],[14,5,1],[14,6,1],[14,7,1],[14,8,1],[14,9,1],[14,10,1],[14,11,1],[14,12,1],[14,13,1],[14,14,1]]
```

</details>

### 2. Classic Perfect Maze *(1-tile corridors, zero loops)*

Tests strict single-tile corridors, T-junction symmetry, and dead-end recovery. Spawn `S` at `(1, 13)` opens west and south (`lm = 2` or `1`); goal `G` sits at `(13, 1)`.

<details>
<summary>Copy <code>MAZE</code> list</summary>

```python
[[0,0,1],[0,1,1],[0,2,1],[0,3,1],[0,4,1],[0,5,1],[0,6,1],[0,7,1],[0,8,1],[0,9,1],[0,10,1],[0,11,1],[0,12,1],[0,13,1],[0,14,1],[1,0,1],[1,1,0],[1,2,0],[1,3,0],[1,4,1],[1,5,0],[1,6,0],[1,7,0],[1,8,1],[1,9,0],[1,10,0],[1,11,0],[1,12,0],[1,13,2],[1,14,1],[2,0,1],[2,1,1],[2,2,1],[2,3,0],[2,4,1],[2,5,0],[2,6,1],[2,7,0],[2,8,1],[2,9,0],[2,10,1],[2,11,1],[2,12,1],[2,13,0],[2,14,1],[3,0,1],[3,1,0],[3,2,1],[3,3,0],[3,4,0],[3,5,0],[3,6,1],[3,7,0],[3,8,1],[3,9,0],[3,10,1],[3,11,0],[3,12,1],[3,13,0],[3,14,1],[4,0,1],[4,1,0],[4,2,1],[4,3,1],[4,4,1],[4,5,1],[4,6,1],[4,7,0],[4,8,1],[4,9,0],[4,10,1],[4,11,0],[4,12,1],[4,13,0],[4,14,1],[5,0,1],[5,1,0],[5,2,0],[5,3,0],[5,4,0],[5,5,0],[5,6,0],[5,7,0],[5,8,1],[5,9,0],[5,10,1],[5,11,0],[5,12,0],[5,13,0],[5,14,1],[6,0,1],[6,1,0],[6,2,1],[6,3,1],[6,4,1],[6,5,1],[6,6,1],[6,7,1],[6,8,1],[6,9,0],[6,10,1],[6,11,0],[6,12,1],[6,13,1],[6,14,1],[7,0,1],[7,1,0],[7,2,1],[7,3,0],[7,4,1],[7,5,0],[7,6,1],[7,7,0],[7,8,1],[7,9,0],[7,10,1],[7,11,0],[7,12,0],[7,13,0],[7,14,1],[8,0,1],[8,1,0],[8,2,1],[8,3,0],[8,4,1],[8,5,0],[8,6,1],[8,7,0],[8,8,1],[8,9,0],[8,10,1],[8,11,1],[8,12,1],[8,13,0],[8,14,1],[9,0,1],[9,1,0],[9,2,0],[9,3,0],[9,4,1],[9,5,0],[9,6,0],[9,7,0],[9,8,1],[9,9,0],[9,10,1],[9,11,0],[9,12,1],[9,13,0],[9,14,1],[10,0,1],[10,1,1],[10,2,1],[10,3,0],[10,4,1],[10,5,0],[10,6,1],[10,7,0],[10,8,1],[10,9,0],[10,10,1],[10,11,0],[10,12,1],[10,13,0],[10,14,1],[11,0,1],[11,1,0],[11,2,0],[11,3,0],[11,4,1],[11,5,0],[11,6,1],[11,7,0],[11,8,1],[11,9,0],[11,10,1],[11,11,0],[11,12,1],[11,13,0],[11,14,1],[12,0,1],[12,1,0],[12,2,1],[12,3,1],[12,4,1],[12,5,0],[12,6,1],[12,7,0],[12,8,1],[12,9,0],[12,10,1],[12,11,0],[12,12,1],[12,13,0],[12,14,1],[13,0,1],[13,1,3],[13,2,0],[13,3,0],[13,4,0],[13,5,0],[13,6,1],[13,7,0],[13,8,0],[13,9,0],[13,10,1],[13,11,0],[13,12,0],[13,13,0],[13,14,1],[14,0,1],[14,1,1],[14,2,1],[14,3,1],[14,4,1],[14,5,1],[14,6,1],[14,7,1],[14,8,1],[14,9,1],[14,10,1],[14,11,1],[14,12,1],[14,13,1],[14,14,1]]
```

</details>

### 3. Loopy Cross-Quadrants *(4-way center spawn)*

Symmetric intersections, floating wall loops, and two narrow dead-end chimneys along column 7. Spawn `S` at `(7, 7)` opens in all 4 directions (`lm = 0, 1, 2, 3`); goal `G` sits at `(1, 13)`.

<details>
<summary>Copy <code>MAZE</code> list</summary>

```python
[[0,0,1],[0,1,1],[0,2,1],[0,3,1],[0,4,1],[0,5,1],[0,6,1],[0,7,1],[0,8,1],[0,9,1],[0,10,1],[0,11,1],[0,12,1],[0,13,1],[0,14,1],[1,0,1],[1,1,0],[1,2,0],[1,3,0],[1,4,0],[1,5,0],[1,6,1],[1,7,0],[1,8,1],[1,9,0],[1,10,0],[1,11,0],[1,12,0],[1,13,3],[1,14,1],[2,0,1],[2,1,0],[2,2,1],[2,3,1],[2,4,0],[2,5,1],[2,6,1],[2,7,0],[2,8,1],[2,9,0],[2,10,1],[2,11,0],[2,12,1],[2,13,0],[2,14,1],[3,0,1],[3,1,0],[3,2,1],[3,3,0],[3,4,0],[3,5,0],[3,6,1],[3,7,0],[3,8,1],[3,9,0],[3,10,1],[3,11,0],[3,12,1],[3,13,0],[3,14,1],[4,0,1],[4,1,0],[4,2,1],[4,3,0],[4,4,1],[4,5,0],[4,6,1],[4,7,0],[4,8,1],[4,9,0],[4,10,1],[4,11,0],[4,12,1],[4,13,0],[4,14,1],[5,0,1],[5,1,0],[5,2,0],[5,3,0],[5,4,1],[5,5,0],[5,6,0],[5,7,0],[5,8,0],[5,9,0],[5,10,1],[5,11,0],[5,12,0],[5,13,0],[5,14,1],[6,0,1],[6,1,1],[6,2,1],[6,3,0],[6,4,1],[6,5,1],[6,6,1],[6,7,0],[6,8,1],[6,9,1],[6,10,1],[6,11,0],[6,12,1],[6,13,1],[6,14,1],[7,0,1],[7,1,0],[7,2,0],[7,3,0],[7,4,0],[7,5,0],[7,6,0],[7,7,2],[7,8,0],[7,9,0],[7,10,0],[7,11,0],[7,12,0],[7,13,0],[7,14,1],[8,0,1],[8,1,1],[8,2,1],[8,3,0],[8,4,1],[8,5,1],[8,6,1],[8,7,0],[8,8,1],[8,9,1],[8,10,1],[8,11,0],[8,12,1],[8,13,1],[8,14,1],[9,0,1],[9,1,0],[9,2,0],[9,3,0],[9,4,1],[9,5,0],[9,6,0],[9,7,0],[9,8,0],[9,9,0],[9,10,1],[9,11,0],[9,12,0],[9,13,0],[9,14,1],[10,0,1],[10,1,0],[10,2,1],[10,3,0],[10,4,1],[10,5,0],[10,6,1],[10,7,0],[10,8,1],[10,9,0],[10,10,1],[10,11,0],[10,12,1],[10,13,0],[10,14,1],[11,0,1],[11,1,0],[11,2,1],[11,3,0],[11,4,0],[11,5,0],[11,6,1],[11,7,0],[11,8,1],[11,9,0],[11,10,0],[11,11,0],[11,12,1],[11,13,0],[11,14,1],[12,0,1],[12,1,0],[12,2,1],[12,3,1],[12,4,1],[12,5,0],[12,6,1],[12,7,0],[12,8,1],[12,9,1],[12,10,0],[12,11,1],[12,12,1],[12,13,0],[12,14,1],[13,0,1],[13,1,0],[13,2,0],[13,3,0],[13,4,0],[13,5,0],[13,6,1],[13,7,0],[13,8,1],[13,9,0],[13,10,0],[13,11,0],[13,12,0],[13,13,0],[13,14,1],[14,0,1],[14,1,1],[14,2,1],[14,3,1],[14,4,1],[14,5,1],[14,6,1],[14,7,1],[14,8,1],[14,9,1],[14,10,1],[14,11,1],[14,12,1],[14,13,1],[14,14,1]]
```

</details>

### 4. Outer Ring & Pillar Vault *(central guarded goal)*

Long outer corridors wrapping around an open pillar room, with goal `G` at `(7, 7)` sealed behind a single south-facing doorway at `(8, 7)`. Spawn `S` at `(13, 1)` is forced north (`lm = 0`).

<details>
<summary>Copy <code>MAZE</code> list</summary>

```python
[[0,0,1],[0,1,1],[0,2,1],[0,3,1],[0,4,1],[0,5,1],[0,6,1],[0,7,1],[0,8,1],[0,9,1],[0,10,1],[0,11,1],[0,12,1],[0,13,1],[0,14,1],[1,0,1],[1,1,0],[1,2,0],[1,3,0],[1,4,0],[1,5,0],[1,6,0],[1,7,0],[1,8,0],[1,9,0],[1,10,0],[1,11,0],[1,12,0],[1,13,0],[1,14,1],[2,0,1],[2,1,0],[2,2,1],[2,3,1],[2,4,1],[2,5,1],[2,6,1],[2,7,1],[2,8,1],[2,9,1],[2,10,1],[2,11,0],[2,12,1],[2,13,0],[2,14,1],[3,0,1],[3,1,0],[3,2,1],[3,3,0],[3,4,0],[3,5,0],[3,6,0],[3,7,0],[3,8,0],[3,9,0],[3,10,0],[3,11,0],[3,12,1],[3,13,0],[3,14,1],[4,0,1],[4,1,0],[4,2,1],[4,3,0],[4,4,1],[4,5,0],[4,6,0],[4,7,0],[4,8,0],[4,9,0],[4,10,1],[4,11,0],[4,12,1],[4,13,0],[4,14,1],[5,0,1],[5,1,0],[5,2,1],[5,3,0],[5,4,0],[5,5,0],[5,6,1],[5,7,0],[5,8,1],[5,9,0],[5,10,0],[5,11,0],[5,12,1],[5,13,0],[5,14,1],[6,0,1],[6,1,0],[6,2,1],[6,3,0],[6,4,0],[6,5,1],[6,6,1],[6,7,1],[6,8,1],[6,9,1],[6,10,0],[6,11,0],[6,12,1],[6,13,0],[6,14,1],[7,0,1],[7,1,0],[7,2,1],[7,3,0],[7,4,0],[7,5,1],[7,6,0],[7,7,3],[7,8,0],[7,9,1],[7,10,0],[7,11,0],[7,12,1],[7,13,0],[7,14,1],[8,0,1],[8,1,0],[8,2,1],[8,3,0],[8,4,0],[8,5,1],[8,6,1],[8,7,0],[8,8,1],[8,9,1],[8,10,0],[8,11,0],[8,12,1],[8,13,0],[8,14,1],[9,0,1],[9,1,0],[9,2,1],[9,3,0],[9,4,0],[9,5,0],[9,6,1],[9,7,0],[9,8,1],[9,9,0],[9,10,0],[9,11,0],[9,12,1],[9,13,0],[9,14,1],[10,0,1],[10,1,0],[10,2,1],[10,3,0],[10,4,1],[10,5,0],[10,6,0],[10,7,0],[10,8,0],[10,9,0],[10,10,1],[10,11,0],[10,12,1],[10,13,0],[10,14,1],[11,0,1],[11,1,0],[11,2,1],[11,3,0],[11,4,0],[11,5,0],[11,6,0],[11,7,0],[11,8,0],[11,9,0],[11,10,0],[11,11,0],[11,12,1],[11,13,0],[11,14,1],[12,0,1],[12,1,0],[12,2,1],[12,3,0],[12,4,1],[12,5,1],[12,6,1],[12,7,1],[12,8,1],[12,9,1],[12,10,1],[12,11,1],[12,12,1],[12,13,0],[12,14,1],[13,0,1],[13,1,2],[13,2,1],[13,3,0],[13,4,0],[13,5,0],[13,6,0],[13,7,0],[13,8,0],[13,9,0],[13,10,0],[13,11,0],[13,12,0],[13,13,0],[13,14,1],[14,0,1],[14,1,1],[14,2,1],[14,3,1],[14,4,1],[14,5,1],[14,6,1],[14,7,1],[14,8,1],[14,9,1],[14,10,1],[14,11,1],[14,12,1],[14,13,1],[14,14,1]]
```

</details>

## Known Limitations & Future Ideas

- **Dead-end bounce:** With binary `ts` (old vs. new), leaving a dead end into an already-visited hallway rarely hits a fresh tile immediately, so dead ends can temporarily trap the bot in back-and-forth loops.
- **Uncapped weights:** Weights accumulate with `+= 0.5` indefinitely; adding a weight cap, decay, or dead-end penalty is on the radar.
- **Statistical benchmarking:** Comparing frozen trained weights against a fresh blank dictionary over multi-run batches (mean/median) instead of single runs.
- **Not true goal-seeking yet:** Rewards discovery of new tiles rather than shortest paths to the goal.
