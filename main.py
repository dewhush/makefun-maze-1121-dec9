"""Fastest-path solver for a batch of grid mazes (make.fun 64-Maze Blitz).

Reads the only file in /input (<id>.in), writes one answer per maze to
/output/<id>.out: the minimum 4-directional steps from S to E, or -1.

Two exact BFS engines, picked per maze:
- Bitset BFS: the grid (newlines included as blocked bits, stride C+1) is
  one big int; a whole BFS frontier dilates with four shifts.  Runs
  bidirectionally at first so a walled-off pocket exhausts immediately,
  then switches to unidirectional once both frontiers are wide.
- Cell BFS (bidirectional, smaller frontier first) for corridor mazes
  (perfect/serpentine/spiral), where the frontier is ~1 cell wide and
  thousands of bitset levels would each scan the whole grid.  Corridor
  mazes are recognised by their tiny fraction of degree>=3 junction
  cells, computed with a few big-int ops on the open-cell mask.
"""
import os

# '.' 'S' 'E' -> '1', everything else ('#', '\n') -> '0', for int(..., 2).
_BIT = bytes(49 if i in (46, 83, 69) else 48 for i in range(256))
# '#' and '\n' -> 3 (blocked), everything else -> 0 (unvisited).
_WALL = bytes(3 if i in (35, 10) else 0 for i in range(256))


def _cell_bfs(rows, cols, grid):
    """Bidirectional BFS over cells; marks 1 = from S, 2 = from E, 3 = wall."""
    stride = cols + 1
    pad = b"\x03" * (stride + 1)
    vis = bytearray(pad)
    vis += grid.translate(_WALL)
    vis += pad
    off = stride + 1
    start = grid.find(83) + off  # 'S'
    goal = grid.find(69) + off  # 'E'
    vis[start] = 1
    vis[goal] = 2
    front_a = [start]
    front_b = [goal]
    dist_a = dist_b = 0
    # The two visited sets are exact BFS balls of radii dist_a / dist_b and
    # stay disjoint until they meet, so the first meeting gives the exact
    # distance dist_a + dist_b.
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            dist_a += 1
            nxt = []
            append = nxt.append
            for p in front_a:
                n = p - 1
                v = vis[n]
                if not v:
                    vis[n] = 1
                    append(n)
                elif v == 2:
                    return dist_a + dist_b
                n = p + 1
                v = vis[n]
                if not v:
                    vis[n] = 1
                    append(n)
                elif v == 2:
                    return dist_a + dist_b
                n = p - stride
                v = vis[n]
                if not v:
                    vis[n] = 1
                    append(n)
                elif v == 2:
                    return dist_a + dist_b
                n = p + stride
                v = vis[n]
                if not v:
                    vis[n] = 1
                    append(n)
                elif v == 2:
                    return dist_a + dist_b
            front_a = nxt
        else:
            dist_b += 1
            nxt = []
            append = nxt.append
            for p in front_b:
                n = p - 1
                v = vis[n]
                if not v:
                    vis[n] = 2
                    append(n)
                elif v == 1:
                    return dist_a + dist_b
                n = p + 1
                v = vis[n]
                if not v:
                    vis[n] = 2
                    append(n)
                elif v == 1:
                    return dist_a + dist_b
                n = p - stride
                v = vis[n]
                if not v:
                    vis[n] = 2
                    append(n)
                elif v == 1:
                    return dist_a + dist_b
                n = p + stride
                v = vis[n]
                if not v:
                    vis[n] = 2
                    append(n)
                elif v == 1:
                    return dist_a + dist_b
            front_b = nxt
    return -1


def _bit_bfs(cols, grid, open_mask):
    """Bitset BFS.  Cell i is bit (size-1-i); neighbours are +-1 / +-stride,
    and newline bits are 0 in open_mask, so rows never wrap."""
    stride = cols + 1
    size = len(grid)
    front_a = 1 << (size - 1 - grid.find(83))  # 'S'
    front_b = 1 << (size - 1 - grid.find(69))  # 'E'
    target = front_b
    unvis_a = open_mask ^ front_a
    unvis_b = open_mask ^ front_b
    dist_a = dist_b = 0
    rounds = 0
    while front_a and front_b:
        dist_a += 1
        front_a = ((front_a << 1) | (front_a >> 1)
                   | (front_a << stride) | (front_a >> stride)) & unvis_a
        # front_a is a subset of open cells; any bit missing from unvis_b
        # is a cell already reached from E, i.e. the balls have met.
        if front_a & unvis_b != front_a:
            return dist_a + dist_b
        unvis_a ^= front_a
        if not front_a:
            break
        dist_b += 1
        front_b = ((front_b << 1) | (front_b >> 1)
                   | (front_b << stride) | (front_b >> stride)) & unvis_b
        if front_b & unvis_a != front_b:
            return dist_a + dist_b
        unvis_b ^= front_b
        rounds += 1
        if rounds == 6:
            rounds = 0
            if front_a.bit_count() > 4 and front_b.bit_count() > 4:
                # Neither side is a pocket; one frontier is cheaper now.
                while front_a:
                    dist_a += 1
                    front_a = ((front_a << 1) | (front_a >> 1)
                               | (front_a << stride)
                               | (front_a >> stride)) & unvis_a
                    if front_a & target:
                        return dist_a
                    unvis_a ^= front_a
                return -1
    return -1


def _solve_one(rows, cols, grid):
    open_mask = int(grid.translate(_BIT), 2)
    if rows * cols > 1200:
        stride = cols + 1
        left = open_mask << 1
        right = open_mask >> 1
        up = open_mask << stride
        down = open_mask >> stride
        # Open cells with >=3 open neighbours: an opposite pair plus one more.
        junctions = (((left & right) & (up | down))
                     | ((up & down) & (left | right))) & open_mask
        if not junctions or junctions.bit_count() * 20 < open_mask.bit_count() * 3:
            return _cell_bfs(rows, cols, grid)
    return _bit_bfs(cols, grid, open_mask)


def solve(data):
    """Parse the whole input file (bytes) and return the list of answers."""
    nl = data.find(b"\n")
    count = int(data[:nl])
    pos = nl + 1
    answers = []
    append = answers.append
    for _ in range(count):
        nl = data.find(b"\n", pos)
        space = data.find(b" ", pos, nl)
        rows = int(data[pos:space])
        cols = int(data[space + 1:nl])
        start = nl + 1
        size = rows * (cols + 1)
        append(_solve_one(rows, cols, data[start:start + size]))
        pos = start + size
    return answers


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        answers = solve(f.read())
    os.makedirs("/output", exist_ok=True)
    out_name = name.rsplit(".", 1)[0] + ".out" if "." in name else name + ".out"
    with open("/output/" + out_name, "wb") as f:
        f.write(("\n".join(map(str, answers)) + "\n").encode())


if __name__ == "__main__":
    main()
