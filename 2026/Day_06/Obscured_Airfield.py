#Part-1
import os, math
from collections import defaultdict, deque
print("Advent of Code 2026 - Day 6")
print("Obscured Airfield")
print("--- Part 1 ---")

# creates the graph of lights - neighbors
# connections are not directional, so each link is added in both directions
# (some lights never have their own line, they only appear as neighbors)
graph = defaultdict(set)
with open(os.path.join(os.path.dirname(__file__), 'input.txt')) as f:
    for line in f:
        light, other = line.strip().split('-')  # '5-7,6,2' -> '5' and '7,6,2'
        neighbors = other.split(',')            # '7,6,2'   -> ['7','6','2']
        for n in neighbors:
            graph[light].add(n)
            graph[n].add(light)

# for part 1 we peel the grid like an onion, removing the outer layer each round
# the outer layer is made of the lights with less than 4 neighbors (corners 2, borders 3)
# removing a layer of a n x n grid leaves a (n-2) x (n-2) grid
#
# after the first layer we don't need to scan the whole graph again:
# the next layer is made exactly of the neighbors of the lights we just removed
#
# we stop when only one light is left: the center of the grid

todo = [node for node in graph if len(graph[node]) < 4]    # first outer layer
g_ = {k: set(v) for k, v in graph.items()}                 # real copy, graph is needed in part 2
while len(todo) > 1:
    nxt = set()                     # lights of the next layer
    for t in todo:                  # for each outer node
        for n in g_.pop(t):         # pop the outer node from the graph
            g_[n].remove(t)         # remove the popped node as neighbor
            if n not in todo:       # neighbors in the current layer are removed in this round
                nxt.add(n)          # the others are the next layer
    todo = nxt

print(todo)


#Part-2
print("--- Part 2 ---")

# for part 2 we need the (r, c) position of every light
#
# we take two corners on the same side: A at (0, 0) and B at (0, n-1)
# the distance (number of wires) of a light at (r, c) from them is:
#   dA = r + c
#   dB = r + (n - 1 - c)
# subtracting the two: dA - dB = 2c - (n - 1), so
#   c = (dA - dB + n - 1) / 2
#   r = dA - c
#
# the grid we get can be rotated or flipped, it is fixed later with the target lights

# BFS: number of wires from the starting light to every other light
# lights must be explored in order of distance (popleft), so the first time
# we reach a light it is through the shortest path
def distances(graph:dict, starting: str):
    dist  = {starting:0}            # distance of each light reached so far
    queue = deque([starting])       # lights still to explore, closest first
    while queue:
        light = queue.popleft()
        for n in graph[light]:      # for each neighbor
            if n not in dist:       # if never reached before
                dist[n] = dist[light] + 1   # it is one wire further
                queue.append(n)
    return dist

n = int(math.sqrt(len(graph)))                          # the grid is n x n
angles = [k for k,v in graph.items() if len(v) == 2]    # corners have only 2 neighbors
A = angles[0]                                           # any corner
distA = distances(graph, A)
B = [a for a in angles if distA[a] == n-1][0]           # corner on the same side of A (the opposite one is at 2(n-1))
distB = distances(graph, B)

pos = {}                            # (r, c) of each light
for node in graph:
    dA = distA[node]                # = r + c
    dB = distB[node]                # = r + (n - 1 - c)
    c = (dA - dB + n - 1)//2
    r = dA - c
    pos[node] = (r,c)


# the lights 1, 2 and 3 must end up at these coordinates
target = {
    '1': (47,30),
    '2': (29,59),
    '3': (56,35)
}

# the 8 ways a grid can be oriented: 4 rotations and their 4 mirrored versions
# each one is a choice of: swap r and c or not, sign of the first, sign of the second
orientations = [
    lambda p: ( p[0],  p[1]),
    lambda p: ( p[0], -p[1]),
    lambda p: (-p[0],  p[1]),
    lambda p: (-p[0], -p[1]),
    lambda p: ( p[1],  p[0]),
    lambda p: ( p[1], -p[0]),
    lambda p: (-p[1],  p[0]),
    lambda p: (-p[1], -p[0]),
]

# for each orientation we compute the shift that moves light 1 on its target
# then we check if the same orientation and shift move lights 2 and 3 on their targets
# (light 1 always matches, 2 and 3 are the real check: only one orientation works)
#
# one light fixes the shift, two lights fix the rotation, the third fixes the flip

res = None
for t in orientations:
    r1, c1 = t(pos['1'])            # light 1 in this orientation
    dx = target['1'][0] -r1         # shift to put light 1 on its target
    dy = target['1'][1] -c1

    found = True
    for node in ['2','3']:          # check the other two lights
        r, c = t(pos[node])
        if (r+dx, c+dy) != target[node]: found = False

    if found:                       # right orientation: apply it to the light we are looking for
        r, c = t(pos['2026'])
        res = (r+dx, c+dy)
        break
print(res)
