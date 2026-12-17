# SPDX-License-Identifier: MIT
"""Futoshiki blitz solver: MRV backtracking with inequality bounds.

Each cell keeps a bitmask of candidates. Inequality chains tighten
per-cell lower/upper bounds once (longest chain below/above), then
search picks the empty cell with fewest legal values, checking row,
column and direct inequality neighbours. Puzzles are unique, so the
first complete grid is the answer. Input/output follow the batch
contract: /input/<id>.in to /output/<id>.out, stdin/stdout fallback.
Bounds from inequality chains prune most of the grid before search,
so even 8x8 puzzles with sparse givens solve in milliseconds.
"""
import os
import sys
from pathlib import Path


def solve_one(n, grid, cons):
    less = [[] for _ in range(n * n)]   # cells that must exceed me
    greater = [[] for _ in range(n * n)]  # cells that must be below me
    for r1, c1, r2, c2 in cons:
        a, b = r1 * n + c1, r2 * n + c2
        less[a].append(b)
        greater[b].append(a)
    lo = [1] * (n * n)
    hi = [n] * (n * n)
    for _ in range(n):
        for i in range(n * n):
            for j in less[i]:
                lo[j] = max(lo[j], lo[i] + 1)
            for j in greater[i]:
                hi[j] = min(hi[j], hi[i] - 1)
    cells = [grid[r][c] for r in range(n) for c in range(n)]
    row_used = [0] * n
    col_used = [0] * n
    for i, v in enumerate(cells):
        if v:
            row_used[i // n] |= 1 << v
            col_used[i % n] |= 1 << v
    full = (1 << (n + 1)) - 2

    def candidates(i):
        mask = full & ~row_used[i // n] & ~col_used[i % n]
        out = []
        v = lo[i]
        while v <= hi[i]:
            if mask >> v & 1:
                ok = True
                for j in less[i]:
                    if cells[j] and v >= cells[j]:
                        ok = False
                        break
                if ok:
                    for j in greater[i]:
                        if cells[j] and v <= cells[j]:
                            ok = False
                            break
                if ok:
                    out.append(v)
            v += 1
        return out

    def search(left):
        if left == 0:
            return True
        best, best_opts = -1, None
        for i in range(n * n):
            if cells[i] == 0:
                opts = candidates(i)
                if not opts:
                    return False
                if best_opts is None or len(opts) < len(best_opts):
                    best, best_opts = i, opts
                    if len(opts) == 1:
                        break
        r, c = divmod(best, n)
        for v in best_opts:
            cells[best] = v
            row_used[r] |= 1 << v
            col_used[c] |= 1 << v
            if search(left - 1):
                return True
            cells[best] = 0
            row_used[r] &= ~(1 << v)
            col_used[c] &= ~(1 << v)
        return False

    search(cells.count(0))
    return [cells[r * n:(r + 1) * n] for r in range(n)]


def run_text(text):
    nums = iter(text.split())
    t = int(next(nums))
    out = []
    for _ in range(t):
        n, k = int(next(nums)), int(next(nums))
        grid = [[int(next(nums)) for _ in range(n)] for _ in range(n)]
        cons = [tuple(int(next(nums)) for _ in range(4)) for _ in range(k)]
        sol = solve_one(n, grid, cons)
        out.extend(" ".join(map(str, row)) for row in sol)
    return "\n".join(out) + "\n"


def main():
    inp = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
    outp = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    files = sorted(inp.glob("*.in")) if inp.is_dir() else []
    if not files:
        sys.stdout.write(run_text(sys.stdin.read()))
        return
    outp.mkdir(parents=True, exist_ok=True)
    for f in files:
        (outp / (f.stem + ".out")).write_text(run_text(f.read_text()))


if __name__ == "__main__":
    main()
