# Futoshiki Blitz: fastest inequality grid solver.
#
# Each cell keeps a bitmask of its possible values. Propagation repeats
# three deductions until nothing changes: a settled value leaves its
# row and column peers, an inequality a < b trims a to values below
# b's largest possibility and b to values above a's smallest, and a
# value with only one home left in a row or column settles there.
# Search then branches on the open cell with fewest possibilities.
# Carrying the inequality bounds through empty cells is what keeps
# the hard 8x8 puzzles inside the time cap; plain backtracking and
# checking inequalities only against filled cells both run past it.
import os
import sys

sys.setrecursionlimit(10000)


def build_tables(n):
    peers = []
    for r in range(n):
        for c in range(n):
            seen = set()
            for k in range(n):
                if k != c:
                    seen.add(r * n + k)
                if k != r:
                    seen.add(k * n + c)
            peers.append(tuple(seen))
    units = []
    for r in range(n):
        units.append(tuple(r * n + c for c in range(n)))
    for c in range(n):
        units.append(tuple(r * n + c for r in range(n)))
    return peers, units


TABLES = {n: build_tables(n) for n in range(4, 9)}


def propagate(dom, n, peers, units, ineq):
    # Returns False on a contradiction; otherwise dom is fully pruned.
    changed = True
    while changed:
        changed = False
        for cell in range(n * n):
            mask = dom[cell]
            if mask == 0:
                return False
            if mask & (mask - 1) == 0:  # settled value
                for peer in peers[cell]:
                    if dom[peer] & mask:
                        if dom[peer] == mask:
                            return False
                        dom[peer] &= ~mask
                        if dom[peer] == 0:
                            return False
                        changed = True
        for a, b in ineq:  # grid[a] < grid[b]
            low_a = (dom[a] & -dom[a]).bit_length()  # smallest value of a
            high_b = dom[b].bit_length()  # largest value of b
            keep_a = (1 << (high_b - 1)) - 1  # values below high_b
            keep_b = ~((1 << low_a) - 1)  # values above low_a
            new_a = dom[a] & keep_a
            new_b = dom[b] & keep_b
            if new_a == 0 or new_b == 0:
                return False
            if new_a != dom[a]:
                dom[a] = new_a
                changed = True
            if new_b != dom[b]:
                dom[b] = new_b
                changed = True
        for unit in units:  # hidden singles
            for value in range(1, n + 1):
                bit = 1 << (value - 1)
                home = -1
                count = 0
                for cell in unit:
                    if dom[cell] & bit:
                        count += 1
                        home = cell
                        if count > 1:
                            break
                if count == 0:
                    return False
                if count == 1 and dom[home] != bit:
                    dom[home] = bit
                    changed = True
    return True


def search(dom, n, peers, units, ineq):
    if not propagate(dom, n, peers, units, ineq):
        return None
    best = -1
    best_size = n + 1
    for cell, mask in enumerate(dom):
        size = mask.bit_count()
        if 1 < size < best_size:
            best = cell
            best_size = size
            if size == 2:
                break
    if best < 0:
        return dom
    mask = dom[best]
    while mask:
        bit = mask & -mask
        mask ^= bit
        trial = dom[:]
        trial[best] = bit
        solved = search(trial, n, peers, units, ineq)
        if solved is not None:
            return solved
    return None


def solve_batch(data):
    numbers = list(map(int, data.split()))
    pos = 0
    puzzles = numbers[pos]
    pos += 1
    out_lines = []
    for _ in range(puzzles):
        n = numbers[pos]
        k = numbers[pos + 1]
        pos += 2
        full = (1 << n) - 1
        dom = []
        for _cell in range(n * n):
            given = numbers[pos]
            pos += 1
            dom.append(1 << (given - 1) if given else full)
        ineq = []
        for _rule in range(k):
            r1, c1, r2, c2 = numbers[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        peers, units = TABLES[n]
        solved = search(dom, n, peers, units, ineq)
        for r in range(n):
            row = []
            for c in range(n):
                row.append(str(solved[r * n + c].bit_length()))
            out_lines.append(" ".join(row))
    return "\n".join(out_lines) + "\n"


def main():
    inputs = []
    if os.path.isdir("/input"):
        inputs = sorted(os.listdir("/input"))
    if inputs:
        name = inputs[0]
        with open(os.path.join("/input", name), "rb") as handle:
            data = handle.read()
        answer = solve_batch(data)
        os.makedirs("/output", exist_ok=True)
        stem = name[:-3] if name.endswith(".in") else name
        with open(os.path.join("/output", stem + ".out"), "w") as handle:
            handle.write(answer)
    else:  # local sample check by hand
        sys.stdout.write(solve_batch(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
