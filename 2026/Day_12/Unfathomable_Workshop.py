#Part-1
import os
import re
import heapq
from collections import deque
print("Advent of Code 2026 - Day 12")
print("Unfathomable Workshop")
print("--- Part 1 ---")


with open(os.path.join(os.path.dirname(__file__), 'input.txt')) as f:
    lines = [line.strip() for line in f if line.strip()]   # non-empty lines only

header = re.compile(r'Room "(?P<name>.)":')

recursive = {}      # room name -> list of N strings (names of sub-rooms)
mundane = {}        # room name -> list of N strings ('#' and '.')

i = 0
while i < len(lines):
    m = header.fullmatch(lines[i])
    n = len(lines[i + 1])                          # side of the drawings (5)
    recursive[m['name']] = lines[i + 1 : i + 1 + n]
    mundane[m['name']] = lines[i + 1 + n : i + 1 + 2 * n]
    i += 1 + 2 * n                                 # jump to the next header


# The final map is far too big to build (9765625 x 9765625 in the example),
# so we never draw it. Instead we only keep, for every room type, a small
# table: the shortest distance from each of its 4 doors to each other door.
#
# - Level 0: a mundane room. The table comes from a BFS on its N x N drawing.
# - Level k+1: a room is an N x N block of level-k rooms. We treat the block
#   as one big room whose doors are the doors of its middle edge rooms, and
#   get its table with a Dijkstra over the block, using the level-k tables.
#
# A path can only enter or leave a mundane room through a door, so walking
# inside a room costs table[door, door'] and stepping through a door into
# the neighbour room costs 1. Each level only needs the level below it.

INF = float('inf')
DOORS = 'LRTB'
h = n // 2
MID = {'L': (h, 0), 'R': (h, n - 1), 'T': (0, h), 'B': (n - 1, h)}  # door cell on each side
STEP = {'L': (0, -1), 'R': (0, 1), 'T': (-1, 0), 'B': (1, 0)}       # move to the neighbour room
OPP = {'L': 'R', 'R': 'L', 'T': 'B', 'B': 'T'}                     # door you arrive at


def base_table(drawing):
    # door-to-door distances inside a mundane room, walking only on '.'
    table = {}
    for a in DOORS:
        start = MID[a]
        dist = {start: 0}
        queue = deque([start])
        while queue:
            r, c = queue.popleft()                 # popleft: closest cells first
            for dr, dc in STEP.values():
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and drawing[nr][nc] == '.' and (nr, nc) not in dist:
                    dist[nr, nc] = dist[r, c] + 1
                    queue.append((nr, nc))
        for b in DOORS:
            table[a, b] = dist.get(MID[b], INF)    # INF: the two doors are not connected
    return table


def dijkstra(grid, table, sources):
    # grid: N x N names of rooms; table: their door-to-door distances
    # a node is (i, j, door) = standing on that door of the room in cell (i, j)
    dist = {}
    heap = []
    for node, d in sources:
        dist[node] = d
        heap.append((d, node))
    heapq.heapify(heap)

    def improve(node, d):
        if d < dist.get(node, INF):
            dist[node] = d
            heapq.heappush(heap, (d, node))

    while heap:
        d, (i, j, door) = heapq.heappop(heap)
        if d > dist[(i, j, door)]:                 # old copy, a shorter one was already used
            continue

        room = table[grid[i][j]]
        for b in DOORS:                            # walk inside the room to another door
            improve((i, j, b), d + room[door, b])

        di, dj = STEP[door]                        # step through the door
        ni, nj = i + di, j + dj
        if 0 <= ni < n and 0 <= nj < n:
            improve((ni, nj, OPP[door]), d + 1)

    return dist


EXPANSIONS = 8

# level 0: tables of the mundane rooms
table = {name: base_table(mundane[name]) for name in mundane}

# T's own map is made of rooms that are expanded EXPANSIONS times,
# so we build the tables up to that level
for level in range(EXPANSIONS):
    new_table = {}
    for name in recursive:
        new_table[name] = {}
        for a in DOORS:
            start = (*MID[a], a)                   # middle room of side a, standing on door a
            dist = dijkstra(recursive[name], table, [(start, 0)])
            for b in DOORS:
                new_table[name][a, b] = dist.get((*MID[b], b), INF)
    table = new_table                              # only the previous level is needed

# final map: T's recursive grid, from the left door of any left-column room
# to the right door of any right-column room
sources = [((r, 0, 'L'), 0) for r in range(n)]
dist = dijkstra(recursive['T'], table, sources)
print(min(dist.get((r, n - 1, 'R'), INF) for r in range(n)))


#Part-2
print("--- Part 2 ---")
print("You have enough stars to DELIVER THE SUPPLIES.")