#Part-1 
import os
from collections import Counter
from math import prod
print("Advent of Code 2026 - Day 1")
print("Dusty Shed")
print("--- Part 1 ---")

with open(os.path.join(os.path.dirname(__file__), 'input.txt')) as f:
    coun = Counter(line.strip() for line in f)

# compute and print the product of the most 3 common items
print(prod(int(n) for n, _ in coun.most_common(3)))

#Part-2 
print("--- Part 2 ---")

# compute and print the product of the least 3 common items
print(prod(int(n) for n, _ in coun.most_common()[-3:]))