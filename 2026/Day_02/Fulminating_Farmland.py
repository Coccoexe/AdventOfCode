#Part-1 
import os
from collections import Counter
print("Advent of Code 2026 - Day 2")
print("Fulminating Farmland")
print("--- Part 1 ---")

data = open(os.path.join(os.path.dirname(__file__), 'input.txt'), 'r').read().strip()

# DISTANCES TABLE
# each waypoint with its own distance to next waypoint
# the compute distace function just need to check 
#   distance[waypoint1][waypoint2]
# to obtain distance from waypoint1 to waypoint2
distances = {
    'r': {'r': 6,'o': 1,'y': 2,'g': 3,'b': 4,'v': 5},
    'o': {'r': 5,'o': 6,'y': 1,'g': 2,'b': 3,'v': 4},
    'y': {'r': 4,'o': 5,'y': 6,'g': 1,'b': 2,'v': 3},
    'g': {'r': 3,'o': 4,'y': 5,'g': 6,'b': 1,'v': 2},
    'b': {'r': 2,'o': 3,'y': 4,'g': 5,'b': 6,'v': 1},
    'v': {'r': 1,'o': 2,'y': 3,'g': 4,'b': 5,'v': 6}
}

# iterates the program and return the total distance
def compute_distance(program: str, starting: str = 'r') -> int:
    d = 0
    f = starting
    for waypoint in program:
        d += distances[f][waypoint]
        f = waypoint
    return d

print(compute_distance(data))

#Part-2 
print("--- Part 2 ---")

# to optimize the program is enough to go through the same color waypoint for 6 distance
# and then go to the next (most distant)
#
# so we count the number of waypoint in each color and place all the same together
# then we pass to the farthest waypoint -> rvbgyo

def optimize_program(program: str) -> str:
    counts = Counter(program)
    return ''.join(c * counts[c] for c in 'rvbgyo')

program = optimize_program(data)
print(compute_distance(program))