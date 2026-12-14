#Part-1
import os, re, sys
from collections import defaultdict, deque
from fractions import Fraction
print("Advent of Code 2026 - Day 7")
print("Lava Flows")
print("--- Part 1 ---")

sys.setrecursionlimit(10000)    # long dependency chains in the real input

def half_points(a:tuple, b:tuple):
    return ((a[0] + b[0])//2, (a[1] + b[1])//2)

def sum_points(a:tuple, b:tuple):
    return (a[0] + b[0], a[1] + b[1])

def position(name: str):
    if name in pos: return pos[name]    # already known ('at' lines or computed before)
    rule = rules[name]
    if rule[0] == 'from':      p = sum_points(position(rule[3]), (rule[1], rule[2]))
    elif rule[0] == 'between': p = half_points(position(rule[1]), position(rule[2]))
    pos[name] = p
    return p

with open(os.path.join(os.path.dirname(__file__), 'input.txt')) as f:
    instructions = f.read().splitlines()

pattern_loc = re.compile(r"(?P<name>[A-Z]+) is at (?P<x>\d+),(?P<y>\d+)")
pattern_ref = re.compile(r"(?P<name>[A-Z]+) is (?P<dx>[+-]\d+),(?P<dy>[+-]\d+) from (?P<ref>[A-Z]+)")
pattern_bet = re.compile(r"(?P<name>[A-Z]+) is between (?P<a>[A-Z]+) and (?P<b>[A-Z]+)")

pos = {}    # known positions
rules = {}  # how to compute the unknown ones
for instruction in instructions:
    if m := pattern_loc.fullmatch(instruction):
        pos[m['name']] = (int(m['x']), int(m['y']))
    elif m := pattern_ref.fullmatch(instruction):
        rules[m['name']] = ('from', int(m['dx']), int(m['dy']), m['ref'])
    elif m := pattern_bet.fullmatch(instruction):
        rules[m['name']] = ('between', m['a'], m['b'])

print(position('SHOVEL'))

#Part-2
print("--- Part 2 ---")

# X has no rule of its own, and some names have more than one instruction,
# so the forward recursion of part 1 is not enough: every instruction is an equation
# and X is found only by solving them together
#
# 1) blocks: 'from' instructions glue names together into rigid blocks
#    (if we know one name of a block we know all of them)
#    each name gets a leader (the block it belongs to) and an offset from the leader:
#       position(name) = position(leader) + offset(name)
#
# 2) 'at' instructions fix the position of some blocks
#
# 3) 'between' instructions become equations between blocks:
#       2*Z = A + B  ->  2*(Lz + oz) - (La + oa) - (Lb + ob) = 0
#    known blocks go on the right side, unknown blocks stay on the left
#
# 4) the equations are solved together with Gauss elimination
#    (fractions avoid rounding errors); x and y have the same equations,
#    so they are solved at the same time with two right sides

at_list, from_list, bet_list = [], [], []
for instruction in instructions:
    if m := pattern_loc.fullmatch(instruction):
        at_list.append((m['name'], int(m['x']), int(m['y'])))
    elif m := pattern_ref.fullmatch(instruction):
        from_list.append((m['name'], m['ref'], int(m['dx']), int(m['dy'])))
    elif m := pattern_bet.fullmatch(instruction):
        bet_list.append((m['name'], m['a'], m['b']))

# 1) blocks, with a BFS over the 'from' links (both directions)
links = defaultdict(list)
for y, x, dx, dy in from_list:      # y = x + d
    links[x].append((y,  dx,  dy))  # from x to y: +d
    links[y].append((x, -dx, -dy))  # from y to x: -d
names = {n for n, _, _ in at_list} | {n for b in bet_list for n in b} | set(links)

leader, offset = {}, {}
for start in names:
    if start in leader: continue                # already in a block
    leader[start], offset[start] = start, (0, 0)   # start is the leader of a new block
    queue = deque([start])
    while queue:
        n = queue.popleft()
        for nb, dx, dy in links[n]:             # every name glued to n
            if nb not in leader:
                leader[nb] = start
                offset[nb] = (offset[n][0] + dx, offset[n][1] + dy)
                queue.append(nb)

# 2) blocks with a known position
known = {}
for n, x, y in at_list:
    known[leader[n]] = (x - offset[n][0], y - offset[n][1])

# 3) one equation for each 'between': sum(coef * leader) = rhs
equations = []
for z, a, b in bet_list:
    coef = defaultdict(Fraction)            # unknown leader -> coefficient
    rhs  = [Fraction(0), Fraction(0)]       # right side, for x and y
    for n, k in ((z, 2), (a, -1), (b, -1)):
        L, (ox, oy) = leader[n], offset[n]
        rhs[0] -= k*ox; rhs[1] -= k*oy      # offsets go on the right side
        if L in known:                      # known blocks go on the right side
            rhs[0] -= k*known[L][0]; rhs[1] -= k*known[L][1]
        else:                               # unknown blocks stay on the left
            coef[L] += k
    coef = {L: k for L, k in coef.items() if k}  # two names of the same block can cancel out
    if coef: equations.append((coef, rhs))

# 4) Gauss-Jordan elimination
def subtract(coef: dict, rhs: list, row: tuple, k):
    # equation -= k * row
    rcoef, rrhs = row
    for v, c in rcoef.items():
        new = coef.get(v, 0) - k*c
        if new: coef[v] = new
        else:   coef.pop(v, None)
    rhs[0] -= k*rrhs[0]; rhs[1] -= k*rrhs[1]

pivots = {}     # unknown -> equation where it has coefficient 1 and appears only there
for coef, rhs in equations:
    coef, rhs = dict(coef), list(rhs)
    for u in [u for u in coef if u in pivots]:  # remove the unknowns already solved by other equations
        subtract(coef, rhs, pivots[u], coef[u])
    if not coef: continue                       # nothing new in this equation
    u = next(iter(coef))                        # this equation now solves u
    k = coef[u]
    coef = {v: c/k for v, c in coef.items()}    # coefficient 1 on u
    rhs  = [rhs[0]/k, rhs[1]/k]
    for prow in pivots.values():                # remove u from the other equations
        if u in prow[0]: subtract(prow[0], prow[1], (coef, rhs), prow[0][u])
    pivots[u] = (coef, rhs)

def locate(name: str):
    L, (ox, oy) = leader[name], offset[name]
    if L in known: x, y = known[L]
    elif L in pivots and len(pivots[L][0]) == 1: x, y = pivots[L][1]  # only L left: determined
    else: return None                                               # depends on free unknowns
    return (int(x) + ox, int(y) + oy)

print(locate('X'))