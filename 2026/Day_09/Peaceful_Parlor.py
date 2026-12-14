#Part-1
import os
from collections import deque
print("Advent of Code 2026 - Day 9")
print("Peaceful Parlor")
print("--- Part 1 ---")

# positions are complex numbers: column + row*1j
# so a direction is just a number to add: right 1, left -1, down 1j, up -1j
DIRECTIONS = (1, -1, 1j, -1j)

# base print time of each trace
COSTS = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13
}

# the two directions each trace connects to
CONNECTS = {
    '|': {-1j, 1j},
    '-': {-1, 1},
    'F': {1j, 1},
    '7': {1j, -1},
    'L': {-1j, 1},
    'J': {-1j, -1},
}

# reverse lookup: pair of directions -> trace (frozenset because a set can't be a dict key)
shape_from_dirs = { frozenset(dirs): shape for shape, dirs in CONNECTS.items() }

with open(os.path.join(os.path.dirname(__file__), 'input.txt')) as f:
    lines = f.read().split()

# grid: position -> character, every damaged trace '.' goes in the queue to be checked
grid = {}
queue = deque()
for r, riga in enumerate(lines):
    for c, ch in enumerate(riga):
        grid[c + r*1j] = ch
        if ch == '.': queue.append(c + r*1j)
grid_ = dict(grid)     # copy of the original board for part 2 (values are strings, a plain copy is enough)

# for part 1 we deduce only the damaged traces that can have a single shape
#
# for each of the 4 directions of a '.' cell, the neighbor can be:
#   - must connect:    a trace that points towards the cell
#   - unknown:         another '.'
#   - cannot connect:  '#', outside the board, or a trace that doesn't point towards the cell
#
# a trace connects in exactly 2 directions, so the cell is solved when:
#   - 2 directions must connect (the unknown ones are 'no'), or
#   - must + unknown are exactly 2 (all of them are 'yes')
#
# when a cell is solved its '.' neighbors get new information, so they go back in the queue

while queue:
    p = queue.pop()
    if grid[p] != '.': continue     # already solved since it was added to the queue

    must, unknown = [], []
    for d in DIRECTIONS:
        ch = grid.get(p + d, '#')   # outside the board behaves like an obstruction
        if ch == '.': unknown.append(d)
        elif ch in CONNECTS and -d in CONNECTS[ch]: must.append(d)  # the neighbor points back at p

    conn = None
    if len(must) == 2: conn = must                                  # already 2 connections
    elif len(must) + len(unknown) == 2: conn = must + unknown       # every possible connection is needed
    else: continue                                                  # not enough information yet

    grid[p] = shape_from_dirs[frozenset(conn)]

    for d in DIRECTIONS:            # neighbors still damaged can now be checked again
        if grid.get(p + d) == '.':
            queue.append(p + d)

# print time = base time * position factor (1 + row + 1000 * column)
total = 0
for p, ch in grid.items():
    if ch in COSTS:
        row = int(p.imag)
        col = int(p.real)
        total += COSTS[ch] * (1 + row + 1000 * col)
print(total)

#Part-2
print("--- Part 2 ---")

# for part 2 every trace must be deduced so that all of them form a single closed loop
#
# instead of the shape of each cell, we look at the connection between two adjacent cells:
# is there a wire between them? True / False / None (unknown)
#
# rule 1: a cell with 2 wires already -> its unknown connections are False
# rule 2: a cell whose wires + unknown connections are exactly 2 -> the unknown ones are True
# rule 3: a wire that closes a loop before every cell is in it is not allowed
#         (a loop through every cell has exactly as many wires as cells)
#
# when the rules can't decide anything else we guess a connection (True, then False)
# and keep going; if the guess leads to a contradiction we try the other value (backtracking)

# one key per connection: the connection p -> p+d is the same as p+d -> p,
# so it is always stored starting from the left/top cell, going right/down
def key(p, d): return (p, d) if d in (1, 1j) else (p + d, -d)

# union-find: the group (chain of wires) a cell belongs to
def find(parent, x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]   # shortcut to keep the chains short
        x = parent[x]
    return x

grid = grid_                                        # original board
cells = [p for p, ch in grid.items() if ch != '#']  # every position that needs a trace
cellset = set(cells)                                # for fast 'is it a cell' checks

# every connection between two adjacent cells starts unknown
# (connections to '#' or outside the board are not stored: they are never wires)
edges = {}
for p in cells:
    for d in DIRECTIONS:
        if p + d in cellset:
            edges[key(p, d)] = None

# traces already on the board fix their 4 connections
for p in cells:
    if grid[p] in CONNECTS:
        for d in DIRECTIONS:
            k = key(p, d)
            if k in edges:
                edges[k] = d in CONNECTS[grid[p]]   # True if the trace points there, False otherwise

# applies rules 1, 2, 3 until nothing changes
# returns False if the board can't be completed (contradiction)
def propagate(edges: dict):
    changed = True
    while changed:
        changed = False

        # rules 1 and 2: every cell has exactly 2 wires
        for p in cells:
            mine    = [key(p, d) for d in DIRECTIONS if key(p,d) in edges]  # connections of p
            yes     = sum([1 for k in mine if edges[k] == True])            # wires already there
            unknown = [k for k in mine if edges[k] == None]                 # still to decide
            if yes > 2 or yes + len(unknown) < 2: return False              # too many or too few wires
            if unknown and yes == 2:                                        # rule 1
                for k in unknown: edges[k] = False
                changed = True
            elif unknown and yes + len(unknown) == 2:                       # rule 2
                for k in unknown: edges[k] = True
                changed = True

        # rule 3: no small closed loops
        # group the cells joined by wires; a wire inside a single group closes a loop
        parent = {p: p for p in cells}
        wires  = 0
        for (p, d), v in edges.items():
            if v == True:
                a = find(parent, p)
                b = find(parent, p + d)
                wires += 1
                if a == b and wires < len(cells): return False  # a loop closed too early
                parent[a] = b                                   # join the two groups

        # an unknown connection inside a single group would close a loop:
        # it's allowed only if it is the last wire of the full loop
        for (p, d), v in edges.items():
            if v == None:
                if find(parent, p) == find(parent, p + d) and wires + 1 < len(cells):
                    edges[(p, d)] = False
                    changed = True
    return True

# applies the rules, then guesses a connection when they get stuck
# returns the solved connections, or None if this branch is impossible
def search(edges: dict):
    if not propagate(edges): return None    # dead end

    unknown = [k for k, v in edges.items() if v == None]
    if not unknown: return edges            # every connection decided: solved

    k = unknown[0]
    for guess in (True, False):
        attempt    = {a: b for a,b in edges.items()}    # copy, so a wrong guess doesn't touch edges
        attempt[k] = guess
        result     = search(attempt)
        if result != None: return result

    return None                             # neither value works

edges = search(edges)

# rebuild the shape of each cell from its 2 wires and add up the print time
total = 0
for p in cells:
    dirs = [d for d in DIRECTIONS if edges.get(key(p, d)) == True]
    shape = shape_from_dirs[frozenset(dirs)]
    row = int(p.imag)
    col = int(p.real)
    total += COSTS[shape] * (1 + row + 1000 * col)
print(total)
