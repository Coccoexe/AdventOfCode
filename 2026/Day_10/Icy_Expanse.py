#Part-1
import os, heapq
from collections import deque
print("Advent of Code 2026 - Day 10")
print("Icy Expanse")
print("--- Part 1 ---")

# positions are complex numbers: column + row*1j
# so a direction is just a number to add: right 1, left -1, down 1j, up -1j
DIRECTIONS = (1, -1, 1j, -1j)

# for part 1 each robot moves on its own, so the answer of a region is
# the sum of the shortest path of each robot to its shelter
#
# every region is split by walls into compartments with one robot and one shelter,
# so each robot can reach exactly one shelter (checked by the assert)

# BFS from a robot: distance of the shelter it can reach
# tiles must be explored in order of distance (popleft), so the first time
# we reach a tile it is through the shortest path
def compute_distance(grid: dict, start):
    dist  = {start:0}           # distance of each tile reached so far
    queue = deque([start])      # tiles still to explore, closest first
    found = []                  # distances of the shelters reached

    while queue:
        p = queue.popleft()
        if grid[p] == 'S': found.append(dist[p])
        for d in DIRECTIONS:
            n = p + d
            if grid.get(n, '#') != '#' and n not in dist:   # walkable and never reached
                dist[n] = dist[p] + 1
                queue.append(n)

    assert len(found) == 1      # one shelter per robot, otherwise we'd need to assign them
    return found[0]

text = open(os.path.join(os.path.dirname(__file__), 'input.txt')).read()

result = 1
for block in text.split('\n\n'):                    # regions are separated by blank lines
    grid = {}
    for r, riga in enumerate(block.splitlines()):
        for c, ch in enumerate(riga):
            grid[c + r*1j] = ch

    region_total = 0
    for p, ch in grid.items():
        if ch != '@': continue                      # only robots
        region_total += compute_distance(grid, p)
    result *= region_total                          # product of the regions
print(result)


#Part-2
print("--- Part 2 ---")

# for part 2 one instruction moves every robot of the region:
# each robot moves in that direction if it can, otherwise it stays where it is
#
# so the robots are no longer independent: the state is the position of all of them together
# (a tuple with one position per robot), and from each state there are 4 next states,
# one for each instruction
#
# we look for the fewest instructions to reach a state where every robot
# is on a shelter at the same time
# (robots on a shelter still follow the instructions, the search handles it by itself
#  because the goal is checked on the whole state)
#
# a plain BFS explores too many states, so we use A*:
# states are expanded in order of  f = g + h
#   g = instructions used so far
#   h = estimate of the instructions still needed
#
# h = the largest distance, among the robots, from its tile to a shelter
# an instruction moves each robot by at most one tile, so we need at least h more
# instructions: h never overestimates, so A* still finds the exact minimum
#
# the distance of every tile to a shelter is precomputed once per region,
# with a BFS that starts from all the shelters at the same time

result = 1
for block in text.split('\n\n'):
    grid = {}
    robots = []                                     # starting position of each robot
    for r, riga in enumerate(block.splitlines()):
        for c, ch in enumerate(riga):
            grid[c + r*1j] = ch
            if ch == '@': robots.append(c + r*1j)

    # where a robot on tile p ends up after the instruction d
    # precomputed, so the BFS doesn't check walls at every step
    move = {}
    for p, ch in grid.items():
        if ch == '#': continue
        for d in DIRECTIONS:
            if grid.get(p + d, '#') != '#': move[(p, d)] = p + d   # free tile: it moves
            else: move[(p, d)] = p                                  # wall: it stays

    # distance of every tile to the nearest shelter
    # BFS starting from all the shelters together (all at distance 0)
    to_shelter = {p: 0 for p, ch in grid.items() if ch == 'S'}
    queue = deque(to_shelter)
    while queue:
        p = queue.popleft()
        for d in DIRECTIONS:
            n = p + d
            if grid.get(n, '#') != '#' and n not in to_shelter:
                to_shelter[n] = to_shelter[p] + 1
                queue.append(n)

    # heuristic: the robot farthest from a shelter
    def h(state): return max(to_shelter[p] for p in state)

    robots = tuple(robots)          # a state must be a tuple to be a dict key
    g = {robots: 0}                 # fewest instructions found so far for each state
    heap = [(h(robots), 0, 0, robots)]  # (f, g, counter, state), smallest f first
    counter = 0                     # breaks ties: two states (tuples of complex) can't be compared
    best = None

    while heap:
        f, steps, _, state = heapq.heappop(heap)
        if steps > g[state]: continue                   # old copy, a shorter way was found later
        if all(grid[p] == 'S' for p in state):          # every robot on a shelter
            best = steps            # A*: the first goal popped is the shortest
            break
        for d in DIRECTIONS:                                    # broadcast one instruction
            nxt = tuple(move[(p, d)] for p in state)            # every robot follows it
            if steps + 1 < g.get(nxt, float('inf')):            # new state, or a shorter way to it
                g[nxt] = steps + 1
                counter += 1
                heapq.heappush(heap, (steps + 1 + h(nxt), steps + 1, counter, nxt))
    result *= best
print(result)
