[![make.fun bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![current rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/dewhush/makefun-maze-1121-dec9/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/dewhush/makefun-maze-1121-dec9/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# 64-Maze Blitz: Fastest Python Solver Wins

Entry for the [make.fun bounty](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142):
given a batch of up to 64 grid mazes, print the minimum number of
4-directional steps from `S` to `E` for each maze, or `-1` if unreachable.
Fastest total CPU time wins.

## How it works

`main.py` (Python 3.13, standard library only) reads the only file in
`/input` (`<id>.in`) and writes one answer line per maze to
`/output/<id>.out`. Two exact BFS engines are picked per maze:

- **Bitset BFS** for open/branching mazes: the grid, newlines included as
  blocked bits, is one big integer, so a whole BFS frontier dilates with
  four shifts. It starts bidirectionally (a walled-off pocket exhausts
  immediately instead of forcing a full-grid search) and switches to a
  single frontier once both sides are wide.
- **Bidirectional cell BFS** for corridor mazes (perfect, serpentine,
  spiral), where the frontier is about one cell wide and thousands of
  bitset levels would each scan the whole grid. Corridor mazes are
  recognised by their tiny fraction of degree-≥3 junction cells,
  computed with a few big-integer operations on the open-cell mask.

## Run

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

## License

MIT — see [LICENSE](LICENSE).
