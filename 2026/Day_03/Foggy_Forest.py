#Part-1 
import os
print("Advent of Code 2026 - Day 3")
print("Foggy Forest")
print("--- Part 1 ---")

def print_bits(line: str, width: int):
    f = f"0{width}b"
    print(format(line, f))

# map the input into a list of bits where 1 is a tree an 0 is empty space
with open(os.path.join(os.path.dirname(__file__), 'input.txt')) as f:
    lines = f.read().split()
width = len(lines[0])
data = [int(line.replace('#','1').replace('.','0'), 2) for line in lines]

# compare the line n with all following lines
# the idea is to compare two rows at distance k bit per bit
# the result is m = where both lines have a tree
# 
# the number of squares that the combination of the two lines is given by shifting the m
# by the distance of the lines
#
# for example:
#       #...#        10001
#       .....        00000
#       .....   -->  00000
#       .....        00000
#       #...#        10001
#
# by comparing the line 0 with line 4:
#
#       10001 & 10001 --> m = 10001
#
# now by shifting m of k=4-0 = 4 we obtain 00001
# now we compare m with the shifted m:
#
#       q = 10001 & 00001 --> 00001
#
# in the given example we found only 1 square (count the 1's in q)
# the number of squares are the left bottom angles that after shifting are in the same column of right top angle
# so it is a square
#
squares = 0
for i in range(len(data)-1):        
    for j in range(i+1, len(data)): 
        m = data[i] & data[j]       
        q = m & (m >> j-i)
        squares += q.bit_count()

print(squares)

#Part-2 
print("--- Part 2 ---")

# a rotated square is made of two parallel sides:
# the upper side goes from A to B, the bottom side goes from C to D
# each side moves r columns to the right and down rows down
#
# the four corners are in rows:
#       A -> i          B -> j = i + down
#       C -> i + r      D -> j + r
#
# for example (r = 2, down = 2):
#       ..A..        00100      row 0 (i)
#       .....        00000
#       C...B   -->  10001      row 2 (j and i+r)
#       .....        00000
#       ..D..        00100      row 4 (j+r)
#
# 1) upper side: B is r columns to the right of A, so we shift row j
#    left by r to put B under A, then AND them:
#
#       00100 & (10001 << 2) --> upper = 00100
#
#    every 1 in upper is a column where an upper side starts
#
# 2) bottom side: same thing with rows i+r and j+r (D is r columns right of C):
#
#       10001 & (00100 << 2) --> bottom = 10000
#
# 3) the bottom side starts down columns to the left of the upper side,
#    so we shift bottom right by down to align C under A:
#
#       10000 >> 2 --> bottom = 00100
#
# 4) q = upper & bottom = 00100 --> 1 square (count the 1's in q)
#
# bits pushed out of the row by the shifts disappear, so no border checks are needed
#
# j starts from i+1 (down >= 1) to count only rotated squares:
# the straight ones (down = 0) were already counted in part 1,
# so squares is not reset and the result is the total of both
# r starts from 1, otherwise straight squares would be counted again
# from their vertical side (and with r = 0, down = 0 every tree would be a square)
#
for i in range(len(data)-1):
    for j in range(i+1, len(data)-1): 
        down = j-i
        for r in range(1, len(data)-j):
            upper  = data[i]   & (data[j]   << r)
            bottom = data[i+r] & (data[j+r] << r)
            bottom = bottom >> down
            q = upper & bottom
            squares += q.bit_count()

print(squares)
