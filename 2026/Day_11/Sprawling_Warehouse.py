#Part-1 
import os, re, math
import operator
print("Advent of Code 2026 - Day 11")
print("Sprawling Warehouse")
print("--- Part 1 ---")

# acc = <left> <op> <right> [if acc <cmp> <limit>]
# left and right can be 'acc' or a number (also negative), op is + or -
# the 'if' part is optional: cmp and limit are None when it's missing
pattern = re.compile(
    r"acc = (?P<left>acc|-?\d+) (?P<op>[+-]) (?P<right>acc|-?\d+)"
    r"(?: if acc (?P<cmp>[<>]) (?P<limit>-?\d+))?"
)

# symbol -> function, so a condition or an operation is a dict lookup
# (operator.lt(a, b) is a < b, operator.sub(a, b) is a - b, ...)
COMPARE   = {'<': operator.lt,  '>': operator.gt}
OPERATORS = {'+': operator.add, '-': operator.sub}

# 'acc' stays a string, numbers become int
def operand(s: str): return s if s == 'acc' else int(s)

# True if the instruction runs with the accumulator at x
def check_condition(cmp, limit, x):
    if cmp is None: return True         # no 'if': it always runs
    return COMPARE[cmp](x,limit)

# each instruction becomes a tuple (left, op, right, cmp, limit)
instructions = []
with open(os.path.join(os.path.dirname(__file__), 'input.txt')) as f:
    while l := f.readline():
        m = pattern.fullmatch(l.strip())
        if not m: continue              # skips empty or malformed lines
        instructions.append((
            operand(m['left']),
            m['op'],
            operand(m['right']),
            m['cmp'],                                           # '<', '>' or None
            int(m['limit']) if m['limit'] is not None else None # number or None
        ))

# part 1: run the program from top to bottom starting with acc = 2026
acc = 2026
for left, op, right, cmp, limit in instructions:
    if not check_condition(cmp, limit, acc): continue   # condition false: skip the instruction
    a = acc if left == 'acc' else left                  # replace 'acc' with its current value
    b = acc if right == 'acc' else right
    acc = OPERATORS[op](a,b)
print(acc)



#Part-2 
print("--- Part 2 ---")

# running the program backwards value by value explodes (the set doubles at every 'if'),
# but the values that lead to 2026 form long runs of consecutive numbers:
# so we work backwards on intervals (lo, hi) instead of single values
#
# for each instruction, an interval of results comes from:
#   - the instruction ran:  the inverse operation applied to the whole interval,
#                           keeping only the part where the condition holds
#   - it was skipped:       the same interval, keeping only the part where the condition doesn't hold
# overlapping or touching intervals are merged, so the list stays small
#
# for example, going back through  acc = 1538 - acc if acc > 1055  with the interval (500, 600):
#   ran:      1538 - (500, 600) = (938, 1038), but it must be > 1055 -> nothing
#   skipped:  (500, 600), it must be <= 1055 -> (500, 600)
#
# at the end, the answer is how many integers are inside the intervals

# common part of two intervals, None if they don't overlap
def intersect(a, b):
    if a is None or b is None: return None
    lo = max(a[0], b[0])
    hi = min(a[1], b[1])
    return (lo, hi) if lo <= hi else None

# interval of values where the condition holds (holds=True) or doesn't hold (holds=False)
def region(cmp, limit, holds):
    if cmp is None:  return (-math.inf, math.inf) if holds else None    # no 'if': it always runs
    if cmp == '<':   return (-math.inf, limit - 1) if holds else (limit, math.inf)
    if cmp == '>':   return (limit + 1, math.inf) if holds else (-math.inf, limit)

# inverse of the operation, on a whole interval
def undo(left, op, right, iv):
    lo, hi = iv
    if left == 'acc':                                       # acc = acc + N  or  acc = acc - N
        n = right if op == '+' else -right
        return (lo - n, hi - n)
    return (left - hi, left - lo)                           # acc = N - acc  (the ends swap)

intervals = [(2026, 2026)]                                 # at the end of the program acc must be 2026
for left, op, right, cmp, limit in instructions[::-1]:     # from the last instruction to the first
    new = []                                                # values before this instruction
    for iv in intervals:
        ran     = intersect(undo(left, op, right, iv), region(cmp, limit, True))   # it ran: undo it
        skipped = intersect(iv, region(cmp, limit, False))                          # it was skipped: same values
        if ran:     new.append(ran)
        if skipped: new.append(skipped)

    # merge overlapping or touching intervals
    # (sorted by start, so each interval can only touch the last one kept)
    new.sort()
    intervals = []
    for lo, hi in new:
        if intervals and lo <= intervals[-1][1] + 1:        # touches the previous one
            intervals[-1] = (intervals[-1][0], max(intervals[-1][1], hi))
        else:
            intervals.append((lo, hi))

print(sum(hi - lo + 1 for lo, hi in intervals))           # integers in (lo, hi): hi - lo + 1