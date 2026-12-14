#Part-1 
import os, math
print("Advent of Code 2026 - Day 8")
print("Word Pass")
print("--- Part 1 ---")

# reads 'Seed: ...', 'Password start: ...', 'Password length: ...'
with open(os.path.join(os.path.dirname(__file__), 'input.txt')) as f:
    l = f.read().splitlines()
    seed   = l[0].split(': ')[1]
    start  = int(l[1].split(': ')[1])
    length = int(l[2].split(': ')[1])

# instead of building the string (too long), we go backwards:
# every letter outside the seed is a copy of a letter that was already in the string,
# so we jump from a position to the position it was copied from, until we land in the seed
#
# step N adds N letters, so after k steps the string has L0 + k(k+1)/2 letters
# for a position p outside the seed:
#   q = p - L0                      position counted from the end of the seed
#   k = largest k with k(k+1)/2 <= q  (steps already finished before p)
#   N = k + 1                       step that wrote p
#   j = q - k(k+1)/2                index of p inside the N letters added by step N
# step N copies positions N-1 .. 2N-2 in reverse order, so p is a copy of 2N-2-j
#
# for example (seed abcde, p = 59):
#   q = 54, k = 9, N = 10, j = 9  ->  p = 9
#   q = 4,  k = 2, N = 3,  j = 1  ->  p = 3
#   3 is in the seed -> 'd'
#
# every jump brings p to about 2*sqrt(2p), so even huge positions need only a few jumps

def find_letter(p:int, seed:str):
    L0 = len(seed)
    while p >= L0:                              # p is not in the seed yet
        q = p - L0                              # position counted from the end of the seed
        k = (math.isqrt(8*q + 1) - 1) // 2      # steps finished before p (solves k(k+1)/2 <= q)
        N = k + 1                               # step that wrote p
        j = q - k*(k+1) // 2                    # index of p inside the block added by step N
        p = 2*N - 2 - j                         # position p was copied from (reversed copy)
    return seed[p]

psw = ""
for i in range(length):
    p = start - 1 + i                   # the puzzle counts from 1, positions start from 0
    psw = psw + find_letter(p, seed)    # each letter is found on its own
print(psw)

#Part-2 
print("--- Part 2 ---")

start = 100000000000000 + start
psw = ""
for i in range(length):
    p = start - 1 + i                   # the puzzle counts from 1, positions start from 0
    psw = psw + find_letter(p, seed)    # each letter is found on its own
print(psw)
