#Part-1 
import os, re, math
print("Advent of Code 2026 - Day 5")
print("Rhythmic Factory")
print("--- Part 1 ---")

# overflow function for part 2, if a button would cause overflow 4 digit it does nothing
def overflow(a:int, b:int):    return a if b > 9999 else b

# operation functions
# - push add a digit to display
# - mult multiply the displaied digit by the pressed one
# - divi divide the displaied digit by the pressed one
# - repl replace all digit A with wigit B
# - octa convert displaied with its octal
# - bksp remove the rightmost digit, 0 if none is left
def push(a:int, b:int):        return overflow(a,int(f'{a}{b}'))
def mult(a:int, b:int):        return overflow(a, int(a*b))
def divi(a:int, b:int):        return overflow(a, int(math.floor(a/b)))
def repl(a:int, b:int, c:int): return overflow(a, int(str(a).replace(str(b),str(c))))
def octa(a:int):               return overflow(a, int(oct(a).split('o')[-1]))
def bksp(a:int):               return 0 if a<10 else int(str(a)[:-1])

# parsing command input
def compute(displayed: int, command: str):
    if m := re.search(r'\[(\d)\]',       command): return push(displayed, int(m.group(1)))
    if m := re.search(r'\[\*(\d)\]',     command): return mult(displayed, int(m.group(1)))
    if m := re.search(r'\[\/(\d)\]',     command): return divi(displayed, int(m.group(1)))
    if m := re.search(r'\[(\d)->(\d)\]', command): return repl(displayed, int(m.group(1)), int(m.group(2)))
    if m := command == '[oct]':                    return octa(displayed)
    if m := command == '[bksp]':                   return bksp(displayed)
    return 0

with open(os.path.join(os.path.dirname(__file__), 'input.txt')) as f:
    commands = f.read().split()

# for part 1 we can explore each digit we can reach by pressing 3 times any command in any combination
# we save a set of reached digits
#
# for each level (1,2,3) we save the reached digit in this level to try command only on those numbers

reached = {0}       # all digit seen
level   = {0}       # digit seen after last command
for i in range(3):  # max 3 press
    new = set()
    for digit in level: # for each digit we reached with 2 press
        for c in commands:  # for each possible command
            nxt = compute(digit, c) # compute the possible outcome
            if nxt not in reached: new.add(nxt) # add the outcome to new if never seen
    reached.update(new) # append new digit to the reached set
    level = new         # update the level set with this round of digit explored
print(sum(reached))

#Part-2 
print("--- Part 2 ---")

# for part 2 we can try every command from every digit we can reach starting from 0
# if we can reach a digit never seen before we have to try all command again for the new digit
# and so on until we try buttons for each digit we can reach

seen = {0}  # digit seen so far      
todo = [0]  # digit still have to try pressing buttons
while todo:
    curr = todo.pop()
    for c in commands:          # for each possible button
        nxt = compute(curr, c)  # compute the possible outcome
        if nxt not in seen:     # if is a new digit
            seen.add(nxt)       # append the digit to the seen set
            todo.append(nxt)    # append the digit to the todo list
print(sum(seen))
