#Part-1
import os
print("Advent of Code 2026 - Day 4")
print("Perilous Pier")
print("--- Part 1 ---")

def print_bits(line: str, width: int):
    f = f"0{width}b"
    print(format(line, f))

def min_instructions(barcode: str) -> int:
    width = len(barcode)

    # one bitmask per color: bit i is 1 if position i has that color ('?' is skipped)
    masks = {'r':0,'o':0,'y':0,'g':0,'b':0,'v':0}
    for i in range(width):
        if barcode[i] != '?':
            masks[barcode[i]] |= 1 << i
    masks = {c: m for c, m in masks.items() if m}
    min_p = max(len(masks),1)
    max_p = width

    # 1) bad distances: d is bad if a color c1 shifted by d
    #    lands on a position of a different color c2
    bad = set()
    for d in range(1, width):
        for c1 in masks:
            for c2 in masks:
                if c1 != c2 and (masks[c1] << d) & masks[c2]:
                    bad.add(d)

    # 2) smallest p such that no bad distance is a multiple of p
    for p in range(min_p, max_p + 1):
        if not any(k in bad for k in range(p, width, p)):
            return p

with open(os.path.join(os.path.dirname(__file__), 'input.txt')) as f:
    lines = f.read().split()

print(sum(min_instructions(line) for line in lines))

#Part-2
print("--- Part 2 ---")

print(min_instructions(''.join(lines)))
