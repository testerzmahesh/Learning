"""DSA notebooks Part 3 — lessons 15-20 (greedy, divide & conquer, tries, advanced trees, bit manipulation, mega practice)."""
from _dsa_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 15 — Greedy Algorithms
# =============================================================================
build_notebook("15_Greedy_Algorithms.ipynb", [
    banner("15", "Greedy Algorithms",
           "Make locally optimal choices at each step — no backtracking needed.",
           learn=[
               "Greedy strategy and exchange argument proof",
               "Interval scheduling and activity selection",
               "Fractional knapsack",
               "Huffman coding",
               "Jump game and gas station",
               "Meeting rooms scheduling",
           ],
           prereq=["Sorting Algorithms", "Heaps"]),
    DIVIDER,

    section(1, "Greedy strategy",
        "A greedy algorithm makes the **locally optimal** choice at each step, hoping to reach the global optimum.  \n\n"
        "**Greedy works when**: local optimal = global optimal (provable by exchange argument)  \n"
        "**Greedy fails when**: need to compare all options (use DP instead)  \n\n"
        "Classic greedy problems: interval scheduling, Huffman codes, Dijkstra, Prim's."),
    *example('''# Greedy vs DP — when greedy fails
# Fractional knapsack: greedy works (sort by value/weight ratio)
# 0/1 knapsack: greedy FAILS — must use DP

# Fractional knapsack — O(n log n)
def fractional_knapsack(weights, values, capacity):
    items = sorted(zip(values, weights), key=lambda x: x[0]/x[1], reverse=True)
    total = 0
    for value, weight in items:
        if capacity <= 0: break
        take   = min(weight, capacity)
        total += take * (value / weight)
        capacity -= take
    return total

weights = [10, 20, 30]; values = [60, 100, 120]; capacity = 50
print(f"Fractional knapsack: {fractional_knapsack(weights, values, capacity):.1f}")  # 240.0
print()

# Counter-example: greedy fails for 0/1 knapsack
# Items: (value=6, weight=4), (value=5, weight=3), (value=5, weight=3), capacity=6
# Greedy by ratio: pick item1 (ratio=1.5), leftover cap=2, can't fit others -> total=6
# Optimal: pick item2 + item3 -> total=10
items = [(6,4),(5,3),(5,3)]
cap = 6
# Greedy
items_sorted = sorted(items, key=lambda x: x[0]/x[1], reverse=True)
total_greedy = 0; remaining = cap
for v, w in items_sorted:
    if w <= remaining: total_greedy += v; remaining -= w
print(f"Greedy 0/1 knapsack: {total_greedy} (suboptimal!)")

# DP gives correct answer
def knapsack_01(items, cap):
    n = len(items)
    dp = [[0]*(cap+1) for _ in range(n+1)]
    for i,(v,w) in enumerate(items,1):
        for c in range(cap+1):
            dp[i][c] = dp[i-1][c]
            if w <= c: dp[i][c] = max(dp[i][c], dp[i-1][c-w]+v)
    return dp[n][cap]

print(f"DP 0/1 knapsack: {knapsack_01(items, cap)} (optimal)")'''),
    DIVIDER,

    section(2, "Interval scheduling",
        "Schedule maximum number of non-overlapping activities — greedy with earliest finish time."),
    *example('''# Activity selection — max non-overlapping intervals
def max_activities(intervals):
    """Sort by end time — always pick earliest-ending activity."""
    intervals.sort(key=lambda x: x[1])
    selected = [intervals[0]]
    for start, end in intervals[1:]:
        if start >= selected[-1][1]:
            selected.append((start, end))
    return selected

intervals = [(1,4),(3,5),(0,6),(5,7),(3,9),(5,9),(6,10),(8,11),(8,12),(2,14),(12,16)]
result = max_activities(intervals)
print(f"Max activities: {len(result)}")
print(f"Selected: {result}")
print()

# Minimum platforms (meeting rooms II)
import heapq
def min_meeting_rooms(intervals):
    """Minimum rooms needed for all meetings."""
    if not intervals: return 0
    intervals.sort()
    heap = []   # end times of ongoing meetings
    for start, end in intervals:
        if heap and heap[0] <= start:
            heapq.heapreplace(heap, end)
        else:
            heapq.heappush(heap, end)
    return len(heap)

meetings = [(0,30),(5,10),(15,20)]
print(f"Min meeting rooms: {min_meeting_rooms(meetings)}")  # 2

# Merge intervals
def merge_intervals(intervals):
    intervals.sort()
    merged = [intervals[0]]
    for start, end in intervals[1:]:
        if start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged

ivs = [(1,3),(2,6),(8,10),(15,18)]
print(f"Merged intervals: {merge_intervals(ivs)}")'''),
    DIVIDER,

    section(3, "Huffman coding",
        "Optimal variable-length encoding — shorter codes for frequent characters."),
    *example('''import heapq
from collections import Counter

class HuffNode:
    def __init__(self, char=None, freq=0, left=None, right=None):
        self.char = char; self.freq = freq
        self.left = left; self.right = right
    def __lt__(self, other): return self.freq < other.freq

def huffman_encoding(text):
    freq  = Counter(text)
    heap  = [HuffNode(c, f) for c, f in freq.items()]
    heapq.heapify(heap)
    while len(heap) > 1:
        l = heapq.heappop(heap)
        r = heapq.heappop(heap)
        heapq.heappush(heap, HuffNode(None, l.freq+r.freq, l, r))
    root = heap[0]
    codes = {}
    def build_codes(node, code=""):
        if node.char is not None: codes[node.char] = code or "0"; return
        build_codes(node.left,  code+"0")
        build_codes(node.right, code+"1")
    build_codes(root)
    return codes

text = "abracadabra"
codes = huffman_encoding(text)
print("Huffman codes:")
freq = Counter(text)
for c, code in sorted(codes.items(), key=lambda x: len(x[1])):
    print(f"  '{c}' freq={freq[c]}: {code} ({len(code)} bits)")
encoded = "".join(codes[c] for c in text)
print(f"Original: {len(text)*8} bits (ASCII)")
print(f"Encoded : {len(encoded)} bits")
print(f"Ratio   : {len(encoded)/(len(text)*8):.2f}")'''),
    DIVIDER,

    section(4, "Jump game and gas station",
        "Greedy simulation — classic interview problems."),
    *example('''# Jump game I — can you reach the last index?
def can_jump(nums):
    """Greedy: track max reachable position."""
    max_reach = 0
    for i, jump in enumerate(nums):
        if i > max_reach: return False
        max_reach = max(max_reach, i + jump)
    return True

# Jump game II — minimum jumps to reach end
def min_jumps(nums):
    """Greedy: at each step, jump as far as possible."""
    jumps = current_end = farthest = 0
    for i in range(len(nums) - 1):
        farthest = max(farthest, i + nums[i])
        if i == current_end:
            jumps += 1; current_end = farthest
    return jumps

nums1 = [2,3,1,1,4]; nums2 = [3,2,1,0,4]
print(f"can_jump {nums1}: {can_jump(nums1)}")   # True
print(f"can_jump {nums2}: {can_jump(nums2)}")   # False
print(f"min_jumps {nums1}: {min_jumps(nums1)}")  # 2
print()

# Gas station — circular route feasible?
def can_complete_circuit(gas, cost):
    """Greedy: if total gas >= total cost, a solution exists. Find starting point."""
    if sum(gas) < sum(cost): return -1
    start = tank = 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0: start = i + 1; tank = 0
    return start

gas  = [1,2,3,4,5]; cost = [3,4,5,1,2]
print(f"Gas station start: {can_complete_circuit(gas, cost)}")  # 3

# Assign cookies (greedy)
def assign_cookies(g, s):
    """g=greed factors of children, s=cookie sizes. Max children satisfied."""
    g.sort(); s.sort()
    child = cookie = 0
    while child < len(g) and cookie < len(s):
        if s[cookie] >= g[child]: child += 1
        cookie += 1
    return child

print(f"Cookies satisfied: {assign_cookies([1,2,3],[1,1])}")  # 1
print(f"Cookies satisfied: {assign_cookies([1,2],[1,2,3])}")  # 2'''),

    tricks([
        "Interval scheduling: sort by end time, pick earliest-ending — classic exchange argument.",
        "Meeting rooms: sort by start, use min-heap of end times — size = rooms needed.",
        "Jump game: track max reachable, advance one index at a time — O(n) O(1).",
        "Gas station: if total gas >= cost, solution exists — find valid start greedily.",
        "Always prove greedy with an exchange argument: 'swapping any two choices doesn't improve the solution'.",
    ]),

    facts([
        "Huffman coding is optimal for symbol-by-symbol encoding — proven by Huffman in 1952.",
        "Greedy algorithms underpin most real-world network protocols and scheduling systems.",
        "Dijkstra's shortest path IS a greedy algorithm — greedily picks the nearest unvisited node.",
        "The Activity Selection Problem was solved by Edsger Dijkstra — foundational CS result.",
    ]),

    pitfalls([
        "Greedy doesn't always give the optimal answer — verify with a proof or use DP.",
        "Interval scheduling: sort by END time, not start time — common mistake.",
        "Gas station: even if total gas >= cost, starting at station 0 may not work.",
        "Coin change: greedy (largest coin first) fails for some denominations — use DP.",
    ]),

    *practice(
        warmup=[
            "Sort intervals by end time and select maximum non-overlapping intervals.",
            "Fractional knapsack: items (value,weight), maximise value in capacity C.",
        ],
        core=[
            "Minimum number of meeting rooms required.",
            "Merge overlapping intervals.",
            "Jump game: can reach last index? minimum jumps?",
            "Assign tasks to minimum number of workers given deadlines.",
        ],
        challenge=[
            "Huffman coding: build encoding tree and compute compression ratio.",
            "Task scheduler: minimum time with cooldown between same tasks.",
            "Largest number: arrange numbers to form the largest possible integer.",
        ],
    ),
    solutions("""import heapq
from collections import Counter

# Task scheduler
def task_scheduler(tasks, n):
    c=Counter(tasks); max_freq=max(c.values())
    max_count=sum(1 for f in c.values() if f==max_freq)
    return max(len(tasks),(max_freq-1)*(n+1)+max_count)

print(task_scheduler(['A','A','A','B','B','B'],2))  # 8
print(task_scheduler(['A','A','A','B','B','B'],0))  # 6

# Largest number
from functools import cmp_to_key
def largest_number(nums):
    def cmp(a,b):
        return -1 if str(a)+str(b)>str(b)+str(a) else (1 if str(a)+str(b)<str(b)+str(a) else 0)
    nums=sorted(nums,key=cmp_to_key(cmp))
    result=''.join(map(str,nums))
    return '0' if result[0]=='0' else result

print(largest_number([10,2]))      # '210'
print(largest_number([3,30,34,5,9]))  # '9534330'

# Non-overlapping intervals (minimum removals)
def erase_overlap(intervals):
    intervals.sort(key=lambda x:x[1]); end=float('-inf'); removals=0
    for s,e in intervals:
        if s>=end: end=e
        else: removals+=1
    return removals

print(erase_overlap([[1,2],[2,3],[3,4],[1,3]]))  # 1
"""),

    quiz([
        ("Why does activity selection sort by end time?", "Exchange argument: swapping an activity with a later-ending one never improves the count. Earliest finish leaves maximum time for future activities."),
        ("When does greedy fail for knapsack?", "0/1 knapsack — you can't take fractions. A high-ratio item might fill the knapsack preventing two medium-ratio items that together have higher total value."),
        ("Gas station greedy insight?", "If total gas >= total cost, exactly one starting station exists. Whenever tank goes negative, skip past — that entire prefix is invalid as a start."),
        ("Huffman coding optimality?", "Proven optimal for prefix-free codes. Most frequent characters get shortest codes, least frequent get longest. Each merge step is locally optimal and leads to global optimal."),
    ]),

    recap([
        "Greedy: locally optimal choices → globally optimal (must prove with exchange argument).",
        "Interval scheduling: sort by end time, always pick earliest-ending — O(n log n).",
        "Jump game: track max reachable — O(n) O(1). Gas station: prefix sum trick.",
        "Huffman: priority queue + merge smallest — optimal variable-length encoding.",
    ]),

    next_lesson("16", "Divide and Conquer"),
])


# =============================================================================
# 16 — Divide and Conquer
# =============================================================================
build_notebook("16_Divide_Conquer.ipynb", [
    banner("16", "Divide and Conquer",
           "Split problems into independent subproblems — merge sort, quickselect, fast power.",
           learn=[
               "Divide and conquer paradigm",
               "Merge sort analysis and inversion counting",
               "Quickselect — kth element in O(n) average",
               "Closest pair of points — O(n log n)",
               "Fast power — O(log n) exponentiation",
               "Strassen matrix multiplication",
           ],
           prereq=["Sorting Algorithms", "Recursion"]),
    DIVIDER,

    section(1, "Divide and conquer paradigm",
        "Three steps:  \n"
        "1. **Divide**: split problem into smaller subproblems  \n"
        "2. **Conquer**: solve subproblems recursively  \n"
        "3. **Combine**: merge solutions to get final answer  \n\n"
        "Key difference from DP: subproblems are **independent** (no overlap)."),
    *example('''# Fast power — O(log n) via divide and conquer
def fast_power(base, exp, mod=None):
    """Compute base^exp using repeated squaring. O(log exp)."""
    if exp == 0: return 1
    if exp % 2 == 0:
        half = fast_power(base, exp//2, mod)
        result = half * half
    else:
        result = base * fast_power(base, exp-1, mod)
    return result % mod if mod else result

# Iterative version
def fast_power_iter(base, exp, mod=None):
    result = 1
    while exp > 0:
        if exp % 2 == 1: result *= base
        base *= base
        exp //= 2
        if mod: result %= mod; base %= mod
    return result

import time
n_tests = [2**10, 2**20, 2**30, 2**50]
for exp in n_tests:
    t = time.perf_counter()
    r = fast_power_iter(2, exp, 10**9+7)
    t = time.perf_counter() - t
    print(f"2^{exp} mod (10^9+7) = {r}, time={t*1e6:.1f}µs")

print()
# Binary exponentiation trace
def power_trace(b, e):
    print(f"  power({b}, {e})")
    if e==0: return 1
    if e%2==0:
        h=power_trace(b,e//2); return h*h
    return b*power_trace(b,e-1)
print("Trace for 2^8:")
power_trace(2,8)'''),
    DIVIDER,

    section(2, "Quickselect",
        "Find kth smallest in O(n) average — partition without full sort."),
    *example('''import random

def quickselect(arr, k):
    """Find kth smallest (0-indexed) in O(n) average."""
    arr = arr[:]   # don't modify original

    def select(lo, hi, k):
        if lo == hi: return arr[lo]
        # Random pivot for O(n) average
        pivot_idx = random.randint(lo, hi)
        arr[pivot_idx], arr[hi] = arr[hi], arr[pivot_idx]
        pivot = arr[hi]; i = lo
        for j in range(lo, hi):
            if arr[j] <= pivot:
                arr[i], arr[j] = arr[j], arr[i]; i += 1
        arr[i], arr[hi] = arr[hi], arr[i]
        # i is now the pivot's final position
        if i == k: return arr[i]
        elif k < i: return select(lo, i-1, k)
        else: return select(i+1, hi, k)

    return select(0, len(arr)-1, k)

import time, random

arr = random.sample(range(10**6), 10**5)
k = len(arr) // 2  # median

t1 = time.perf_counter()
qs_result = quickselect(arr, k)
t1 = time.perf_counter()-t1

t2 = time.perf_counter()
sort_result = sorted(arr)[k]
t2 = time.perf_counter()-t2

print(f"Quickselect (O(n) avg): {qs_result}, time={t1*1000:.1f}ms")
print(f"Sort (O(n log n)      : {sort_result}, time={t2*1000:.1f}ms")
print(f"Results match: {qs_result == sort_result}")
print()

# k most frequent elements using quickselect (partial sort)
from collections import Counter
def top_k_frequent_qs(nums, k):
    count = Counter(nums)
    unique = list(count.keys())
    def partition(lo, hi):
        pivot = count[unique[hi]]; i = lo
        for j in range(lo, hi):
            if count[unique[j]] >= pivot:
                unique[i], unique[j] = unique[j], unique[i]; i+=1
        unique[i], unique[hi] = unique[hi], unique[i]
        return i
    def select(lo, hi):
        if lo < hi:
            idx = partition(lo, hi)
            if idx != k: select(lo, idx-1) if idx > k else select(idx+1, hi)
    select(0, len(unique)-1)
    return unique[:k]

print(f"Top 2 frequent [1,1,1,2,2,3]: {top_k_frequent_qs([1,1,1,2,2,3], 2)}")'''),
    DIVIDER,

    section(3, "Closest pair of points",
        "O(n log n) divide and conquer — faster than O(n^2) brute force."),
    *example('''import math

def closest_pair(points):
    """O(n log n) closest pair using divide and conquer."""
    def dist(p1, p2):
        return math.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)

    def brute_force(pts):
        min_d = float('inf')
        for i in range(len(pts)):
            for j in range(i+1, len(pts)):
                min_d = min(min_d, dist(pts[i], pts[j]))
        return min_d

    def closest_rec(pts_x, pts_y):
        n = len(pts_x)
        if n <= 3: return brute_force(pts_x)
        mid = n // 2; mid_point = pts_x[mid]
        dl = closest_rec(pts_x[:mid], [p for p in pts_y if p[0]<=mid_point[0]])
        dr = closest_rec(pts_x[mid:], [p for p in pts_y if p[0]>mid_point[0]])
        d = min(dl, dr)
        # Strip: points within d of midline
        strip = [p for p in pts_y if abs(p[0]-mid_point[0]) < d]
        for i in range(len(strip)):
            j = i + 1
            while j < len(strip) and (strip[j][1]-strip[i][1]) < d:
                d = min(d, dist(strip[i], strip[j])); j += 1
        return d

    pts_x = sorted(points)
    pts_y = sorted(points, key=lambda p: p[1])
    return closest_rec(pts_x, pts_y)

# Test
import random
random.seed(42)
points = [(random.uniform(0,100), random.uniform(0,100)) for _ in range(20)]

# Brute force
min_d_bf = float('inf')
for i in range(len(points)):
    for j in range(i+1, len(points)):
        d = math.sqrt((points[i][0]-points[j][0])**2 + (points[i][1]-points[j][1])**2)
        min_d_bf = min(min_d_bf, d)

min_d_dc = closest_pair(points)
print(f"Brute force: {min_d_bf:.6f}")
print(f"Divide & conquer: {min_d_dc:.6f}")
print(f"Match: {abs(min_d_bf - min_d_dc) < 1e-9}")'''),
    DIVIDER,

    section(4, "Strassen matrix multiplication",
        "Reduces matrix multiply from O(n^3) to O(n^2.807) using 7 multiplications instead of 8."),
    *example('''# Standard matrix multiplication — O(n^3)
def matmul(A, B):
    n = len(A); m = len(B[0]); k = len(B)
    C = [[0]*m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            for l in range(k):
                C[i][j] += A[i][l] * B[l][j]
    return C

# Strassen — O(n^2.807), educational 2x2 case
def strassen_2x2(A, B):
    a,b,c,d = A[0][0],A[0][1],A[1][0],A[1][1]
    e,f,g,h = B[0][0],B[0][1],B[1][0],B[1][1]
    M1 = (a+d)*(e+h)   # 7 multiplications
    M2 = (c+d)*e
    M3 = a*(f-h)
    M4 = d*(g-e)
    M5 = (a+b)*h
    M6 = (c-a)*(e+f)
    M7 = (b-d)*(g+h)
    C = [
        [M1+M4-M5+M7, M3+M5],
        [M2+M4,       M1-M2+M3+M6]
    ]
    return C

A = [[1,2],[3,4]]; B = [[5,6],[7,8]]
standard = matmul(A, B)
strassen = strassen_2x2(A, B)
print("Standard result:", standard)
print("Strassen result:", strassen)
print(f"Match: {standard == strassen}")
print()
print("Strassen's key insight:")
print("  Standard: 8 multiplications, 4 additions")
print("  Strassen: 7 multiplications, 18 additions")
print("  For large n: multiplications dominate -> O(n^2.807) vs O(n^3)")
print("  Master theorem: T(n) = 7T(n/2) + O(n^2) -> O(n^log_2(7)) = O(n^2.807)")'''),

    tricks([
        "Fast power: halve the exponent each step — O(log n) instead of O(n).",
        "Quickselect: O(n) average with random pivot — use for top-k instead of full sort.",
        "Divide and conquer: prove T(n) = aT(n/b) + f(n) then apply Master Theorem.",
        "Closest pair: only check at most 7 points in the strip — O(n) per merge level.",
        "Strassen: not useful in practice for small matrices — overhead of 18 additions beats 1 multiply.",
    ]),

    facts([
        "Karatsuba multiplication (1962) was the first D&C algorithm to beat O(n^2) for numbers.",
        "Strassen (1969) was the first sub-cubic matrix multiplication — caused a major theoretical breakthrough.",
        "The current best matrix multiplication is O(n^2.371) by Williams (2023).",
        "FFT (Fast Fourier Transform) is divide and conquer — fundamental to signal processing, MP3.",
    ]),

    pitfalls([
        "Quickselect O(n^2) worst case with bad pivot — always randomise.",
        "D&C subproblems must be independent — if overlapping, use DP instead.",
        "Strassen has large constant factors — standard multiply is faster for n < 100.",
        "Closest pair strip: must check points within distance d, not just d/2.",
    ]),

    *practice(
        warmup=[
            "Implement fast power iteratively — compute 2^100 mod (10^9 + 7).",
            "Implement quickselect to find the 3rd smallest in [3,1,4,1,5,9,2,6].",
        ],
        core=[
            "Count inversions in an array using merge sort — O(n log n).",
            "Find kth largest element using quickselect.",
            "Median of an unsorted array using quickselect.",
            "Find the majority element (appears > n/2 times) using D&C.",
        ],
        challenge=[
            "Closest pair of points — O(n log n) D&C solution.",
            "Implement Karatsuba multiplication for large integers.",
            "Find the kth element in union of two sorted arrays — O(log(m+n)).",
        ],
    ),
    solutions("""import random

# Count inversions with merge sort
def count_inversions(arr):
    if len(arr)<=1: return arr,0
    mid=len(arr)//2
    l,li=count_inversions(arr[:mid]); r,ri=count_inversions(arr[mid:])
    merged=[]; count=li+ri; i=j=0
    while i<len(l) and j<len(r):
        if l[i]<=r[j]: merged.append(l[i]); i+=1
        else: merged.append(r[j]); count+=len(l)-i; j+=1
    merged+=l[i:]+r[j:]
    return merged,count

_,c=count_inversions([5,4,3,2,1])
print(f'Inversions in [5,4,3,2,1]: {c}')  # 10

# Majority element D&C
def majority_element(nums):
    def majority(lo,hi):
        if lo==hi: return nums[lo]
        mid=(lo+hi)//2
        l=majority(lo,mid); r=majority(mid+1,hi)
        if l==r: return l
        lc=sum(1 for i in range(lo,hi+1) if nums[i]==l)
        rc=sum(1 for i in range(lo,hi+1) if nums[i]==r)
        return l if lc>rc else r
    return majority(0,len(nums)-1)

print(majority_element([3,2,3]))     # 3
print(majority_element([2,2,1,1,1,2,2]))  # 2

# Kth element in two sorted arrays O(log(m+n))
def kth_in_two_sorted(a,b,k):
    if not a: return b[k-1]
    if not b: return a[k-1]
    ia=ib=k//2-1
    if ia>=len(a): ia=len(a)-1
    if ib>=len(b): ib=len(b)-1
    if a[ia]<=b[ib]: return kth_in_two_sorted(a[ia+1:],b,k-ia-1)
    return kth_in_two_sorted(a,b[ib+1:],k-ib-1)

print(kth_in_two_sorted([1,3,5],[2,4,6],4))  # 4
"""),

    quiz([
        ("Fast power time complexity?", "O(log n) — each recursive call halves the exponent. For exp=64: 64→32→16→8→4→2→1→0 = 7 steps = log2(64)."),
        ("Quickselect average case vs worst case?", "Average O(n) with random pivot — each partition reduces problem by ~half. Worst case O(n^2) with bad pivot (e.g., always picks min). Random pivot makes worst case extremely unlikely."),
        ("D&C vs DP — key distinction?", "D&C: subproblems are independent — can solve in parallel, combine results. DP: subproblems overlap — cache to avoid recomputing. Merge sort=D&C, Fibonacci=DP."),
        ("Strassen's advantage?", "7 recursive multiplications instead of 8. By Master Theorem: T(n)=7T(n/2)+O(n^2) → O(n^log_2(7)) ≈ O(n^2.807) vs standard O(n^3). Only matters for very large matrices."),
    ]),

    recap([
        "D&C: divide into independent subproblems, solve, combine — analyse with Master Theorem.",
        "Fast power: O(log n) by squaring — `pow(base, exp, mod)` in Python does this.",
        "Quickselect: O(n) average — partial sort to find kth element without full sorting.",
        "Closest pair: O(n log n) — split at median x, recurse, check strip of width 2d.",
    ]),

    next_lesson("17", "Tries"),
])


# =============================================================================
# 17 — Tries
# =============================================================================
build_notebook("17_Tries.ipynb", [
    banner("17", "Tries",
           "Prefix trees — O(m) string operations where m = word length.",
           learn=[
               "Trie node structure and implementation",
               "Insert, search, and startsWith operations",
               "Longest common prefix",
               "Word dictionary with wildcards (DFS)",
               "Autocomplete system",
               "Trie-based string sorting and counting",
           ],
           prereq=["Trees", "Hash Tables"]),
    DIVIDER,

    section(1, "Trie fundamentals",
        "A trie (prefix tree) is an n-ary tree where:  \n"
        "- Each node represents a character  \n"
        "- Root represents empty string  \n"
        "- Path from root to a marked node = a word  \n\n"
        "**Time**: O(m) insert/search where m = word length  \n"
        "**Space**: O(ALPHABET_SIZE * m * n)"),
    *example('''class TrieNode:
    def __init__(self):
        self.children = {}   # char -> TrieNode
        self.is_end   = False

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word):
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end = True

    def search(self, word):
        node = self.root
        for char in word:
            if char not in node.children: return False
            node = node.children[char]
        return node.is_end

    def starts_with(self, prefix):
        node = self.root
        for char in prefix:
            if char not in node.children: return False
            node = node.children[char]
        return True

    def count_words(self):
        def dfs(node):
            count = 1 if node.is_end else 0
            for child in node.children.values():
                count += dfs(child)
            return count
        return dfs(self.root)

trie = Trie()
words = ["apple", "app", "application", "apply", "banana", "band"]
for w in words: trie.insert(w)

print("Search:")
for w in ["app", "apple", "apt", "appl"]:
    print(f"  search({w!r}) = {trie.search(w)}")

print("Starts with:")
for p in ["app", "ban", "bz", "a"]:
    print(f"  starts_with({p!r}) = {trie.starts_with(p)}")

print(f"Total words: {trie.count_words()}")'''),
    DIVIDER,

    section(2, "Longest common prefix",
        "Find the longest string that is a prefix of all words in a list."),
    *example('''class TrieNode:
    def __init__(self): self.children={}; self.is_end=False

class Trie:
    def __init__(self): self.root=TrieNode()
    def insert(self,w):
        n=self.root
        for c in w:
            if c not in n.children: n.children[c]=TrieNode()
            n=n.children[c]
        n.is_end=True

def longest_common_prefix(strs):
    if not strs: return ""
    trie = Trie()
    for s in strs: trie.insert(s)
    # Walk down the trie as long as: single child, not end of a word
    node = trie.root; prefix = []
    while len(node.children) == 1 and not node.is_end:
        char = next(iter(node.children))
        prefix.append(char)
        node = node.children[char]
    return "".join(prefix)

test_cases = [
    ["flower","flow","flight"],
    ["dog","racecar","car"],
    ["interspecies","interstellar","interstate"],
]
for strs in test_cases:
    print(f"LCP of {strs}: {longest_common_prefix(strs)!r}")
print()

# All words with a given prefix (autocomplete)
def autocomplete(trie, prefix):
    node = trie.root
    for c in prefix:
        if c not in node.children: return []
        node = node.children[c]
    results = []
    def dfs(n, path):
        if n.is_end: results.append(prefix + path)
        for c, child in sorted(n.children.items()):
            dfs(child, path + c)
    dfs(node, "")
    return results

trie = Trie()
for w in ["apple","app","application","apply","apt","apricot","banana"]:
    trie.insert(w)
print(f"Autocomplete 'app': {autocomplete(trie, 'app')}")
print(f"Autocomplete 'ap' : {autocomplete(trie, 'ap')}")'''),
    DIVIDER,

    section(3, "Word dictionary with wildcards",
        "Support `.` as wildcard matching any single character."),
    *example('''class WordDictionary:
    class Node:
        def __init__(self): self.children={}; self.is_end=False

    def __init__(self): self.root=self.Node()

    def add_word(self, word):
        node=self.root
        for c in word:
            if c not in node.children: node.children[c]=self.Node()
            node=node.children[c]
        node.is_end=True

    def search(self, word):
        def dfs(node, i):
            if i==len(word): return node.is_end
            c=word[i]
            if c=='.':
                return any(dfs(child, i+1) for child in node.children.values())
            if c not in node.children: return False
            return dfs(node.children[c], i+1)
        return dfs(self.root, 0)

wd=WordDictionary()
for w in ["bad","dad","mad"]: wd.add_word(w)
print(f"search('pad') = {wd.search('pad')}")  # False
print(f"search('bad') = {wd.search('bad')}")  # True
print(f"search('.ad') = {wd.search('.ad')}")  # True
print(f"search('b..') = {wd.search('b..')}")  # True
print()

# Count distinct prefixes / words that share prefix
class TrieWithCount:
    class Node:
        def __init__(self): self.children={}; self.count=0; self.is_end=False

    def __init__(self): self.root=self.Node()

    def insert(self,word):
        node=self.root
        for c in word:
            if c not in node.children: node.children[c]=self.Node()
            node=node.children[c]; node.count+=1
        node.is_end=True

    def count_prefix(self,prefix):
        node=self.root
        for c in prefix:
            if c not in node.children: return 0
            node=node.children[c]
        return node.count

tc=TrieWithCount()
for w in ["apple","app","application","apply","banana"]: tc.insert(w)
print(f"Words with prefix 'app': {tc.count_prefix('app')}")  # 4
print(f"Words with prefix 'ban': {tc.count_prefix('ban')}")  # 1'''),
    DIVIDER,

    section(4, "Advanced trie patterns",
        "XOR trie, trie sort, and efficient prefix counting."),
    *example('''# Maximum XOR of two numbers using binary trie
class BitTrie:
    class Node:
        def __init__(self): self.children=[None,None]

    def __init__(self): self.root=self.Node()

    def insert(self,num):
        node=self.root
        for i in range(31,-1,-1):
            bit=(num>>i)&1
            if not node.children[bit]: node.children[bit]=self.Node()
            node=node.children[bit]

    def max_xor(self,num):
        node=self.root; xor=0
        for i in range(31,-1,-1):
            bit=(num>>i)&1; want=1-bit
            if node.children[want]: xor|=(1<<i); node=node.children[want]
            else: node=node.children[bit]
        return xor

def find_maximum_xor(nums):
    bt=BitTrie()
    for n in nums: bt.insert(n)
    return max(bt.max_xor(n) for n in nums)

print(f"Max XOR of [3,10,5,25,2,8]: {find_maximum_xor([3,10,5,25,2,8])}")  # 28
print()

# Replace words with shortest root prefix
def replace_words(dictionary, sentence):
    class Node:
        def __init__(self): self.children={}; self.word=None
    root=Node()
    for w in dictionary:
        n=root
        for c in w:
            if c not in n.children: n.children[c]=Node()
            n=n.children[c]
        n.word=w

    def replace(word):
        n=root
        for c in word:
            if c not in n.children: break
            n=n.children[c]
            if n.word: return n.word
        return word

    return ' '.join(replace(w) for w in sentence.split())

d=["cat","bat","rat"]
s="the cattle was rattled by the battery"
print(f"Replace words: {replace_words(d,s)}")'''),

    tricks([
        "Trie search/insert: O(m) where m = word length — independent of number of words.",
        "Wildcard search: DFS through all children when `.` encountered — prune early.",
        "XOR trie: store bits from MSB to LSB — greedily pick opposite bit for max XOR.",
        "TrieNode count: store `count` at each node = number of words passing through.",
        "Compress trie (radix tree) when chains are long — reduces space by merging single-child chains.",
    ]),

    facts([
        "The word 'trie' comes from 're-TRIE-val' — coined by Edward Fredkin in 1960.",
        "Tries are used in autocomplete (Google search), spell checkers, IP routing tables.",
        "Patricia trie (compressed trie) is used in IP routing — each node stores a bit position.",
        "Python's dict is essentially a character-keyed trie for string lookup — hash table wins in practice.",
    ]),

    pitfalls([
        "Not handling is_end flag — search('app') returns True even if only 'apple' was inserted.",
        "Memory usage: naive trie with 26 children per node uses O(26 * m * n) — use dict instead.",
        "Forgetting to handle the wildcard case exhaustively — must try ALL children for '.'.",
        "Empty string edge case: insert('') — mark root.is_end = True.",
    ]),

    *practice(
        warmup=[
            "Implement Trie with insert, search, and startsWith.",
            "Find all words in a trie that start with prefix 'un'.",
        ],
        core=[
            "Find the longest common prefix of a list of strings.",
            "Word dictionary with . wildcard support.",
            "Autocomplete: return top 3 suggestions for each prefix as user types.",
            "Count words in trie that share a given prefix.",
        ],
        challenge=[
            "Maximum XOR of two numbers in an array using a binary trie.",
            "Replace words with shortest root prefix from a dictionary.",
            "Implement a suffix trie for all suffixes of a string.",
        ],
    ),
    solutions("""# Autocomplete system (search suggestions)
class TrieNode:
    def __init__(self): self.children={}; self.is_end=False; self.words=[]

class AutocompleteSystem:
    def __init__(self, sentences, times):
        self.root=TrieNode(); self.current=''
        for s,t in zip(sentences,times):
            self._insert(s,t)
    def _insert(self,s,t):
        n=self.root
        for c in s:
            if c not in n.children: n.children[c]=TrieNode()
            n=n.children[c]
            if (s,t) not in [(w,wt) for w,wt in n.words]: n.words.append((s,t))
            n.words.sort(key=lambda x:(-x[1],x[0])); n.words=n.words[:3]
        n.is_end=True
    def input(self,c):
        if c=='#':
            # add current input to system
            self._insert(self.current,1)
            self.current=''; return []
        self.current+=c
        n=self.root
        for ch in self.current:
            if ch not in n.children: return []
            n=n.children[ch]
        return [w for w,_ in n.words]

ac=AutocompleteSystem(["i love you","island","iroman","i love leetcode"],[5,3,2,2])
print(ac.input('i'))
print(ac.input(' '))
print(ac.input('a'))
print(ac.input('#'))
"""),

    quiz([
        ("Trie vs hash set for word lookup?", "Hash set: O(m) average, O(m) space per word. Trie: O(m) always, shares common prefixes — O(total characters). Trie wins for prefix queries; hash set wins for exact lookups with no prefix operations."),
        ("Trie insert/search time complexity?", "O(m) where m = length of the word. Independent of how many words are stored — unlike BST O(m log n) or hash O(m)."),
        ("How does wildcard search work in trie?", "DFS with backtracking: for regular char, follow that child. For '.', recursively try all children and return True if any succeeds."),
        ("XOR trie — why binary (bit) trie?", "XOR of two numbers is maximized by choosing opposite bits at each position. Binary trie from MSB allows greedy bit-by-bit selection in O(32) = O(1) per query."),
    ]),

    recap([
        "Trie: O(m) insert/search — shares common prefixes, ideal for prefix queries and autocomplete.",
        "Wildcard: DFS through all children on '.' — prune when no children or word can't match.",
        "count field: number of words passing through — O(1) prefix count after O(m) insert.",
        "Binary trie: store integers bit by bit — O(1) max-XOR query per element.",
    ]),

    next_lesson("18", "Advanced Trees"),
])


# =============================================================================
# 18 — Advanced Trees
# =============================================================================
build_notebook("18_Advanced_Trees.ipynb", [
    banner("18", "Advanced Trees",
           "Segment trees, Fenwick trees, AVL trees — efficient range queries and updates.",
           learn=[
               "Segment tree — range queries and point updates",
               "Lazy propagation for range updates",
               "Fenwick tree (Binary Indexed Tree) — prefix sums",
               "AVL tree — self-balancing BST overview",
               "Sparse table — O(1) range minimum/maximum query",
           ],
           prereq=["Trees", "Binary Search Trees"]),
    DIVIDER,

    section(1, "Segment tree",
        "Segment tree supports both **range queries** and **point updates** in O(log n)."),
    *example('''class SegmentTree:
    """Sum segment tree — range sum query, point update."""
    def __init__(self, arr):
        self.n   = len(arr)
        self.tree = [0] * (4 * self.n)
        self._build(arr, 0, 0, self.n-1)

    def _build(self, arr, node, lo, hi):
        if lo == hi:
            self.tree[node] = arr[lo]; return
        mid = (lo+hi)//2
        self._build(arr, 2*node+1, lo, mid)
        self._build(arr, 2*node+2, mid+1, hi)
        self.tree[node] = self.tree[2*node+1] + self.tree[2*node+2]

    def update(self, idx, val, node=0, lo=0, hi=None):
        if hi is None: hi = self.n - 1
        if lo == hi: self.tree[node] = val; return
        mid = (lo+hi)//2
        if idx <= mid: self.update(idx, val, 2*node+1, lo, mid)
        else:          self.update(idx, val, 2*node+2, mid+1, hi)
        self.tree[node] = self.tree[2*node+1] + self.tree[2*node+2]

    def query(self, l, r, node=0, lo=0, hi=None):
        if hi is None: hi = self.n - 1
        if r < lo or hi < l: return 0   # out of range
        if l <= lo and hi <= r: return self.tree[node]  # full overlap
        mid = (lo+hi)//2
        return (self.query(l, r, 2*node+1, lo, mid) +
                self.query(l, r, 2*node+2, mid+1, hi))

arr = [1, 3, 5, 7, 9, 11]
st = SegmentTree(arr)
print(f"Array: {arr}")
print(f"Sum [0,2] = {st.query(0,2)}")   # 9
print(f"Sum [1,4] = {st.query(1,4)}")   # 24
print(f"Sum [0,5] = {st.query(0,5)}")   # 36
st.update(3, 10)
print(f"After update index 3 to 10:")
print(f"Sum [1,4] = {st.query(1,4)}")   # 27 (3+5+10+9)'''),
    DIVIDER,

    section(2, "Fenwick tree (Binary Indexed Tree)",
        "Simpler than segment tree — O(log n) prefix sums and point updates."),
    *example('''class FenwickTree:
    """1-indexed BIT for prefix sum queries and point updates."""
    def __init__(self, n):
        self.n = n
        self.tree = [0] * (n + 1)

    def update(self, i, delta):
        """Add delta to position i (1-indexed)."""
        while i <= self.n:
            self.tree[i] += delta
            i += i & (-i)   # move to parent

    def prefix_sum(self, i):
        """Sum of elements [1..i]."""
        total = 0
        while i > 0:
            total += self.tree[i]
            i -= i & (-i)   # move to responsible ancestor
        return total

    def range_sum(self, l, r):
        """Sum of [l..r] (1-indexed)."""
        return self.prefix_sum(r) - self.prefix_sum(l-1)

    @classmethod
    def from_array(cls, arr):
        ft = cls(len(arr))
        for i, x in enumerate(arr, 1):
            ft.update(i, x)
        return ft

arr = [1, 3, 5, 7, 9, 11]
ft = FenwickTree.from_array(arr)
print(f"Array: {arr}")
print(f"Prefix sum [1..3] = {ft.prefix_sum(3)}")  # 9
print(f"Range sum [2..5]  = {ft.range_sum(2,5)}")  # 24
ft.update(4, 3)   # arr[3] += 3 -> arr[3] = 10
print(f"After update arr[4] += 3:")
print(f"Range sum [2..5]  = {ft.range_sum(2,5)}")  # 27
print()
print("BIT trick: i & (-i) = lowest set bit of i")
for i in range(1,9):
    lsb = i & (-i)
    print(f"  i={i:3d} ({i:04b}) -> lsb={lsb:3d} ({lsb:04b})")'''),
    DIVIDER,

    section(3, "Sparse table",
        "O(n log n) preprocessing, O(1) range min/max queries (immutable array)."),
    *example('''import math

class SparseTable:
    """O(n log n) build, O(1) RMQ (Range Minimum Query)."""
    def __init__(self, arr):
        n  = len(arr)
        k  = int(math.log2(n)) + 1 if n > 0 else 1
        self.st = [[float('inf')]*n for _ in range(k)]
        self.st[0] = arr[:]
        for j in range(1, k):
            for i in range(n - (1<<j) + 1):
                self.st[j][i] = min(self.st[j-1][i], self.st[j-1][i+(1<<(j-1))])

    def query_min(self, l, r):
        """Minimum in arr[l..r] inclusive. O(1)."""
        length = r - l + 1
        k = int(math.log2(length))
        return min(self.st[k][l], self.st[k][r-(1<<k)+1])

arr = [2, 4, 3, 1, 6, 7, 8, 9, 1, 7]
spt = SparseTable(arr)
queries = [(0,3),(2,6),(0,9),(4,8)]
print(f"Array: {arr}")
for l, r in queries:
    print(f"  min[{l}..{r}] = {spt.query_min(l,r)}  (actual {min(arr[l:r+1])})")
print()

# Segment tree vs Fenwick vs Sparse table comparison
print("Comparison:")
print(f"{'Structure':20s} {'Build':8s} {'Query':8s} {'Update':8s} {'Range Update':12s}")
print("-"*60)
data = [
    ("Segment Tree",  "O(n)",       "O(log n)", "O(log n)", "O(log n)+lazy"),
    ("Fenwick Tree",  "O(n log n)", "O(log n)", "O(log n)", "Not direct"),
    ("Sparse Table",  "O(n log n)", "O(1)",     "N/A",      "N/A"),
    ("Prefix Array",  "O(n)",       "O(1)",     "O(n)",     "N/A"),
]
for name, build, query, update, range_upd in data:
    print(f"{name:20s} {build:8s} {query:8s} {update:8s} {range_upd}")'''),
    DIVIDER,

    section(4, "AVL tree overview",
        "Self-balancing BST — guarantees O(log n) height via rotations."),
    *example('''class AVLNode:
    def __init__(self, val):
        self.val    = val
        self.left   = self.right = None
        self.height = 1

def height(n): return n.height if n else 0
def balance_factor(n): return height(n.left) - height(n.right) if n else 0
def update_height(n):
    if n: n.height = 1 + max(height(n.left), height(n.right))

def rotate_right(y):
    x  = y.left; T2 = x.right
    x.right = y; y.left = T2
    update_height(y); update_height(x)
    return x

def rotate_left(x):
    y  = x.right; T2 = y.left
    y.left = x; x.right = T2
    update_height(x); update_height(y)
    return y

def avl_insert(root, val):
    if not root: return AVLNode(val)
    if val < root.val: root.left = avl_insert(root.left, val)
    elif val > root.val: root.right = avl_insert(root.right, val)
    else: return root
    update_height(root)
    bf = balance_factor(root)
    # Left Left
    if bf > 1 and val < root.left.val:   return rotate_right(root)
    # Right Right
    if bf < -1 and val > root.right.val: return rotate_left(root)
    # Left Right
    if bf > 1 and val > root.left.val:
        root.left = rotate_left(root.left); return rotate_right(root)
    # Right Left
    if bf < -1 and val < root.right.val:
        root.right = rotate_right(root.right); return rotate_left(root)
    return root

def inorder(n):
    if not n: return []
    return inorder(n.left) + [n.val] + inorder(n.right)

# Demonstrate AVL balancing
root = None
for v in [10, 20, 30, 40, 50, 25]:   # would be skewed without AVL
    root = avl_insert(root, v)
    h = height(root)
    print(f"  Insert {v:3d}: height={h}, root={root.val}, inorder={inorder(root)}")'''),

    tricks([
        "Segment tree size: allocate 4*n array — safe for all n.",
        "Fenwick tree: `i & (-i)` gives the lowest set bit — key to parent/child navigation.",
        "Sparse table: only for static arrays (no updates) — query is O(1) vs O(log n) for segtree.",
        "Segment tree for sum: tree[node] = tree[left] + tree[right]. For min: use min.",
        "AVL vs Red-Black: AVL is more strictly balanced (faster lookups), RB faster inserts/deletes.",
    ]),

    facts([
        "Fenwick tree was invented by Peter Fenwick in 1994 — simpler and faster than segment tree.",
        "Segment trees were popularised in competitive programming — widely used in LeetCode hard problems.",
        "AVL trees (Adelson-Velsky and Landis, 1962) were the first self-balancing BSTs.",
        "Sparse table is named after the sparse structure of the lookup table — only O(n log n) non-trivial entries.",
    ]),

    pitfalls([
        "Segment tree: allocate 4*n not 2*n — you may get index out of bounds otherwise.",
        "Fenwick tree is 1-indexed — off-by-one if you forget to shift indices.",
        "Sparse table: only for idempotent operations (min, max, gcd) — not sum.",
        "AVL rotation: update heights of rotated nodes — easy to forget, causes incorrect heights.",
    ]),

    *practice(
        warmup=[
            "Build a sum segment tree and answer 3 range sum queries.",
            "Build a Fenwick tree and compute prefix sums for [1,3,5,7,9,11].",
        ],
        core=[
            "Segment tree: range minimum query with point update.",
            "Fenwick tree: count inversions in an array.",
            "Sparse table: answer 100 range min queries on a static array.",
            "Implement AVL tree insert with automatic rebalancing.",
        ],
        challenge=[
            "Segment tree with lazy propagation for range add + range sum.",
            "2D Fenwick tree for 2D prefix sum with point update.",
            "Order statistics tree: find kth smallest in O(log n) using augmented BST.",
        ],
    ),
    solutions("""# Count inversions using Fenwick tree
class BIT:
    def __init__(self,n): self.n=n; self.tree=[0]*(n+1)
    def update(self,i,d):
        while i<=self.n: self.tree[i]+=d; i+=i&(-i)
    def query(self,i):
        s=0
        while i>0: s+=self.tree[i]; i-=i&(-i)
        return s

def count_inversions_bit(arr):
    # Coordinate compress
    sorted_arr=sorted(set(arr))
    rank={v:i+1 for i,v in enumerate(sorted_arr)}
    n=len(arr); bit=BIT(n); count=0
    for x in arr:
        r=rank[x]
        count+=bit.query(n)-bit.query(r)
        bit.update(r,1)
    return count

print(count_inversions_bit([5,4,3,2,1]))  # 10
print(count_inversions_bit([3,1,2]))      # 2

# Segment tree range min
class SegMinTree:
    def __init__(self,arr):
        self.n=len(arr); self.t=[float('inf')]*(4*self.n)
        self._build(arr,0,0,self.n-1)
    def _build(self,arr,node,lo,hi):
        if lo==hi: self.t[node]=arr[lo]; return
        mid=(lo+hi)//2
        self._build(arr,2*node+1,lo,mid); self._build(arr,2*node+2,mid+1,hi)
        self.t[node]=min(self.t[2*node+1],self.t[2*node+2])
    def query(self,l,r,node=0,lo=0,hi=None):
        if hi is None: hi=self.n-1
        if r<lo or hi<l: return float('inf')
        if l<=lo and hi<=r: return self.t[node]
        mid=(lo+hi)//2
        return min(self.query(l,r,2*node+1,lo,mid),self.query(l,r,2*node+2,mid+1,hi))
    def update(self,idx,val,node=0,lo=0,hi=None):
        if hi is None: hi=self.n-1
        if lo==hi: self.t[node]=val; return
        mid=(lo+hi)//2
        if idx<=mid: self.update(idx,val,2*node+1,lo,mid)
        else: self.update(idx,val,2*node+2,mid+1,hi)
        self.t[node]=min(self.t[2*node+1],self.t[2*node+2])

arr=[2,4,3,1,6,7,8,9,1,7]
smt=SegMinTree(arr)
print(smt.query(0,5))  # 1
smt.update(3,10)
print(smt.query(0,5))  # 2
"""),

    quiz([
        ("Segment tree vs Fenwick tree?", "Both O(log n) update and query. Fenwick: simpler code, faster in practice, only for prefix queries. Segment tree: more general (any associative op), supports range updates with lazy propagation."),
        ("Sparse table — when to use?", "Static array (no updates), many range min/max/gcd queries. O(n log n) build, O(1) query. Not usable for sum (would double-count overlap)."),
        ("Why does i & (-i) work in Fenwick tree?", "Two's complement: -i flips all bits and adds 1. i & (-i) isolates the rightmost set bit. This bit determines how many indices each cell is responsible for."),
        ("AVL vs Red-Black tree practical difference?", "AVL: strictly balanced (|bf|<=1), faster lookups (O(log n) with smaller constant). Red-Black: looser balance, fewer rotations on insert/delete. Java TreeMap uses Red-Black."),
    ]),

    recap([
        "Segment tree: O(n) build, O(log n) point update and range query — general associative ops.",
        "Fenwick tree: O(log n) prefix sum — simpler code, faster, but less general than segtree.",
        "Sparse table: O(n log n) build, O(1) range min/max — only for static arrays.",
        "AVL: height-balanced BST — rotations maintain O(log n) height guarantee.",
    ]),

    next_lesson("19", "Bit Manipulation"),
])


# =============================================================================
# 19 — Bit Manipulation
# =============================================================================
build_notebook("19_Bit_Manipulation.ipynb", [
    banner("19", "Bit Manipulation",
           "Elegant O(1) tricks using bitwise operators — subset enumeration, XOR magic.",
           learn=[
               "Bitwise operators: &, |, ^, ~, <<, >>",
               "Common bit tricks: count bits, isolate/remove lowest bit",
               "Single number with XOR",
               "Power of 2, power of 4 checks",
               "Subset enumeration with bitmask",
               "Bitmask DP introduction",
           ],
           prereq=["Arrays", "Dynamic Programming basics"]),
    DIVIDER,

    section(1, "Bitwise operators",
        "| Operator | Name | Example | Result |\n"
        "|----------|------|---------|--------|\n"
        "| `a & b` | AND | `5&3` | `1` |\n"
        "| `a | b` | OR  | `5|3` | `7` |\n"
        "| `a ^ b` | XOR | `5^3` | `6` |\n"
        "| `~a` | NOT (flip) | `~5` | `-6` |\n"
        "| `a << n` | Left shift | `5<<1` | `10` |\n"
        "| `a >> n` | Right shift | `5>>1` | `2` |"),
    *example('''# Bitwise operator demos
a, b = 12, 10   # 1100, 1010 in binary
print(f"a={a:4d} ({a:04b})")
print(f"b={b:4d} ({b:04b})")
print(f"a&b  = {a&b:4d} ({a&b:04b})  AND")
print(f"a|b  = {a|b:4d} ({a|b:04b})  OR")
print(f"a^b  = {a^b:4d} ({a^b:04b})  XOR")
print(f"~a   = {~a:4d} ({(~a)&0xFFFF:016b})  NOT (two's complement)")
print(f"a<<1 = {a<<1:4d} ({a<<1:04b})  left shift  = multiply by 2")
print(f"a>>1 = {a>>1:4d} ({a>>1:04b})  right shift = divide by 2")
print()

# Get, set, clear, toggle a specific bit
def get_bit(n, i):    return (n >> i) & 1
def set_bit(n, i):    return n | (1 << i)
def clear_bit(n, i):  return n & ~(1 << i)
def toggle_bit(n, i): return n ^ (1 << i)
def update_bit(n, i, v): return (n & ~(1<<i)) | (v<<i)

n = 13  # 1101
print(f"n = {n} = {n:04b}")
print(f"get_bit(n, 2)    = {get_bit(n, 2)}")    # 1
print(f"set_bit(n, 1)    = {set_bit(n, 1):04b} = {set_bit(n, 1)}")   # 1111
print(f"clear_bit(n, 3)  = {clear_bit(n, 3):04b} = {clear_bit(n, 3)}")  # 0101
print(f"toggle_bit(n, 0) = {toggle_bit(n, 0):04b} = {toggle_bit(n, 0)}")  # 1100'''),
    DIVIDER,

    section(2, "Classic bit tricks",
        "Essential bit manipulation patterns."),
    *example('''# 1. Count set bits (Brian Kernighan's algorithm)
def count_bits(n):
    count = 0
    while n:
        n &= n - 1    # remove lowest set bit
        count += 1
    return count

# 2. Isolate lowest set bit
def lowest_set_bit(n): return n & (-n)
def remove_lowest_set_bit(n): return n & (n-1)

# 3. Power of 2
def is_power_of_2(n): return n > 0 and (n & (n-1)) == 0

# 4. Power of 4
def is_power_of_4(n):
    return n > 0 and (n & (n-1)) == 0 and (n & 0xAAAAAAAA) == 0

# 5. XOR: single number (one element appears once, all others twice)
def single_number(nums):
    result = 0
    for n in nums: result ^= n
    return result

# 6. XOR: swap without temp
def swap_xor(a, b):
    a ^= b; b ^= a; a ^= b
    return a, b

print("Count bits:")
for n in [0,1,7,15,255,1024]:
    print(f"  {n:5d} = {n:08b}: {count_bits(n)} bits  (built-in: {bin(n).count('1')})")
print()
print("Power of 2:", [n for n in range(1, 20) if is_power_of_2(n)])
print("Power of 4:", [n for n in range(1, 100) if is_power_of_4(n)])
print()
print(f"single_number([2,2,1])     = {single_number([2,2,1])}")        # 1
print(f"single_number([4,1,2,1,2]) = {single_number([4,1,2,1,2])}")    # 4
print()
print(f"swap_xor(5, 9) = {swap_xor(5, 9)}")  # (9, 5)'''),
    DIVIDER,

    section(3, "Subset enumeration",
        "Use bitmask to enumerate all subsets of a set in O(2^n)."),
    *example('''# Enumerate all subsets of a list using bitmask
def all_subsets(arr):
    n = len(arr)
    subsets = []
    for mask in range(1 << n):      # 0 to 2^n - 1
        subset = []
        for i in range(n):
            if mask & (1 << i):     # bit i is set
                subset.append(arr[i])
        subsets.append(subset)
    return subsets

arr = ["a", "b", "c"]
print(f"All subsets of {arr}:")
for i, s in enumerate(all_subsets(arr)):
    print(f"  mask={i:03b}: {s}")
print()

# Enumerate all proper subsets of a mask
def proper_subsets(mask):
    sub = mask
    result = []
    while sub > 0:
        result.append(sub)
        sub = (sub - 1) & mask  # next proper subset
    return result

print(f"Proper subsets of 0b1011 (11):")
for s in proper_subsets(0b1011):
    print(f"  {s:04b} = {s}")
print()

# Bitmask DP: Travelling Salesman Problem (TSP) — O(2^n * n^2)
def tsp(dist):
    n = len(dist)
    INF = float('inf')
    # dp[mask][i] = min cost to visit all cities in mask, ending at i
    dp = [[INF]*n for _ in range(1<<n)]
    dp[1][0] = 0    # start at city 0, only city 0 visited
    for mask in range(1, 1<<n):
        for last in range(n):
            if not (mask & (1<<last)): continue
            if dp[mask][last] == INF: continue
            for nxt in range(n):
                if mask & (1<<nxt): continue
                new_mask = mask | (1<<nxt)
                new_cost = dp[mask][last] + dist[last][nxt]
                if new_cost < dp[new_mask][nxt]:
                    dp[new_mask][nxt] = new_cost
    full = (1<<n) - 1
    return min(dp[full][i] + dist[i][0] for i in range(n))

# Example: 4 cities
dist = [
    [0,10,15,20],
    [10,0,35,25],
    [15,35,0,30],
    [20,25,30,0],
]
print(f"TSP minimum cost for 4 cities: {tsp(dist)}")  # 80'''),
    DIVIDER,

    section(4, "Advanced bit problems",
        "More complex bit manipulation interview problems."),
    *example('''# Two numbers that appear once (all others appear twice)
def single_number_two(nums):
    xor = 0
    for n in nums: xor ^= n   # xor = a ^ b (the two unique numbers)
    # Find a bit that differs between a and b
    diff_bit = xor & (-xor)    # lowest set bit
    a = 0
    for n in nums:
        if n & diff_bit: a ^= n
    return a, xor ^ a

print(f"Two singles in [1,2,1,3,2,5]: {single_number_two([1,2,1,3,2,5])}")  # (3,5)
print()

# Count bits from 0 to n — O(n) DP
def count_bits_range(n):
    dp = [0] * (n+1)
    for i in range(1, n+1):
        dp[i] = dp[i>>1] + (i&1)
    return dp

print(f"Bit counts 0..8: {count_bits_range(8)}")
print()

# Bitwise AND of range [m, n]
def range_bitwise_and(m, n):
    shifts = 0
    while m != n:
        m >>= 1; n >>= 1; shifts += 1
    return m << shifts

print(f"AND of range [5,7]: {range_bitwise_and(5,7)}")    # 4
print(f"AND of range [0,1]: {range_bitwise_and(0,1)}")    # 0
print()

# Sum of two integers without + operator
def add_without_plus(a, b):
    mask = 0xFFFFFFFF  # 32-bit mask
    while b & mask:
        carry = (a & b) << 1
        a ^= b; b = carry
    return a if b == 0 else a & mask

print(f"add_without_plus(1, 2) = {add_without_plus(1, 2)}")   # 3
print(f"add_without_plus(7, 4) = {add_without_plus(7, 4)}")   # 11'''),

    tricks([
        "`n & (n-1)` removes the lowest set bit — count bits in O(number of set bits), not O(32).",
        "`n & (-n)` isolates the lowest set bit — used in Fenwick tree navigation.",
        "XOR: `a ^ a = 0`, `a ^ 0 = a` — XOR all elements to find the unique one.",
        "Power of 2: `n & (n-1) == 0 and n > 0` — single 1-bit in binary.",
        "Left shift by 1 = multiply by 2, right shift by 1 = integer divide by 2.",
    ]),

    facts([
        "Brian Kernighan's bit counting trick was published in 'The C Programming Language' (1978).",
        "XOR is used in RAID arrays for error correction — XOR of n-1 disks can recover the nth.",
        "Bitmask DP solves TSP in O(2^n * n^2) — far better than O(n!) brute force.",
        "Gray code (only 1 bit changes at a time) is used in rotary encoders and error correction.",
    ]),

    pitfalls([
        "Python integers are arbitrary precision — `~n` gives -(n+1), not the bit-flipped 32-bit value.",
        "Use `n & 0xFFFFFFFF` to simulate 32-bit unsigned integers in Python.",
        "Right shift on negative Python int is arithmetic (sign-extended) — `(-1) >> 1 == -1`.",
        "XOR swap fails when a and b are the same variable — `a, b = swap_xor(a, a)` gives 0.",
    ]),

    *practice(
        warmup=[
            "Count the number of 1-bits in an integer using Kernighan's trick.",
            "Check if a number is a power of 2 using bit manipulation.",
            "Find the single number in [4,1,2,1,2] using XOR.",
        ],
        core=[
            "Reverse bits of a 32-bit unsigned integer.",
            "Count bits for all numbers 0 to n — O(n) DP solution.",
            "Find two numbers that appear exactly once (all others appear twice).",
            "Subsets: generate all subsets of [1,2,3] using bitmask.",
        ],
        challenge=[
            "Maximum XOR of two numbers in an array — using trie or bitmask.",
            "TSP with bitmask DP — find minimum cost Hamiltonian path for n <= 15.",
            "Minimum number of bit flips to convert A to B.",
        ],
    ),
    solutions("""# Reverse bits
def reverse_bits(n):
    result=0
    for _ in range(32):
        result=(result<<1)|(n&1); n>>=1
    return result

print(f'{reverse_bits(43261596):032b}')  # reversed

# Count bits 0..n
def count_bits(n):
    dp=[0]*(n+1)
    for i in range(1,n+1): dp[i]=dp[i>>1]+(i&1)
    return dp
print(count_bits(5))  # [0,1,1,2,1,2]

# Hamming distance
def hamming(x,y): return bin(x^y).count('1')
print(hamming(1,4))  # 2

# Min bit flips A to B
def min_flips(a,b):
    xor=a^b; count=0
    while xor: count+=xor&1; xor>>=1
    return count
print(min_flips(10,7))  # 3

# Number of 1 bits using n&(n-1)
def hamming_weight(n):
    count=0
    while n: n&=n-1; count+=1
    return count
print(hamming_weight(11))  # 3 (1011)
"""),

    quiz([
        ("XOR property for finding single number?", "a ^ a = 0 (XOR with self cancels), a ^ 0 = a (XOR with zero preserves). XOR all numbers: paired numbers cancel, leaving only the single number."),
        ("n & (n-1) removes which bit?", "The lowest (rightmost) set bit. E.g., n=12 (1100), n-1=11 (1011), AND=1000. Used to count set bits in O(number of set bits) instead of O(32)."),
        ("Bitmask DP state meaning?", "Each bit in the mask represents whether element i has been included/processed. 2^n possible states — for TSP, dp[mask][i] = min cost to visit cities in mask ending at i."),
        ("Left shift vs multiply by 2?", "1 << k = 2^k exactly. Shifting left by n is equivalent to multiplying by 2^n — much faster in hardware. Used extensively in hash functions and bitmask generation."),
    ]),

    recap([
        "Bit operators: & (AND), | (OR), ^ (XOR), ~ (NOT), << (left shift), >> (right shift).",
        "n & (n-1): remove lowest bit. n & (-n): isolate lowest bit. n & (n-1)==0: power of 2.",
        "XOR tricks: find unique element, swap without temp, detect difference bit.",
        "Bitmask DP: represent subsets as integers — O(2^n * n) for subset problems.",
    ]),

    next_lesson("20", "Mega Practice"),
])


# =============================================================================
# 20 — Mega Practice
# =============================================================================
build_notebook("20_Mega_Practice.ipynb", [
    banner("20", "Mega Practice",
           "50+ problems across all DSA topics — consolidate everything you have learned.",
           learn=[
               "Arrays and strings under time pressure",
               "Tree and graph problem patterns",
               "DP and greedy decision framework",
               "System design data structures",
               "Mock interview simulation",
               "Problem-solving process and communication",
           ],
           prereq=["All previous notebooks"]),
    DIVIDER,

    section(1, "Problem-solving framework",
        "**Before coding**: understand → examples → edge cases → approach → complexity  \n"
        "**Coding**: clean variable names, one loop at a time, handle edge cases  \n"
        "**After coding**: trace through example, check edge cases, complexity analysis  \n\n"
        "**Interview process**:  \n"
        "1. Clarify (2 min)\n"
        "2. Examples and edge cases (2 min)\n"
        "3. Brute force approach (1 min)\n"
        "4. Optimal approach (2 min)\n"
        "5. Code (15 min)\n"
        "6. Test (3 min)"),
    *example('''# Problem-solving process demonstration
def solve_problem(func, test_cases, func_name=""):
    """Helper to run and verify test cases."""
    print(f"Testing {func_name or func.__name__}:")
    for args, expected in test_cases:
        if isinstance(args, tuple):
            result = func(*args)
        else:
            result = func(args)
        status = "PASS" if result == expected else "FAIL"
        print(f"  [{status}] input={args} expected={expected} got={result}")
    print()

# Example: Two Sum
def two_sum(nums, target):
    seen = {}
    for i, n in enumerate(nums):
        if target-n in seen: return [seen[target-n], i]
        seen[n] = i
    return []

solve_problem(two_sum, [
    ((([2,7,11,15], 9)), [0,1]),
    ((([3,2,4], 6)), [1,2]),
    ((([3,3], 6)), [0,1]),
], "two_sum")

# Example: Valid Parentheses
def valid_parens(s):
    stack = []; pairs = {")":'(', "]":"[", "}":"{"}
    for c in s:
        if c in "([{": stack.append(c)
        elif not stack or stack[-1] != pairs[c]: return False
        else: stack.pop()
    return not stack

for s, exp in [("()", True), ("()[]{}", True), ("(]", False), ("{[]}", True)]:
    r = valid_parens(s)
    print(f"  {'PASS' if r==exp else 'FAIL'} valid_parens({s!r}) = {r}")'''),
    DIVIDER,

    section(2, "Arrays and strings — 15 problems",
        "Mixed difficulty — easy, medium, hard."),
    *example('''# 1. Find maximum subarray sum (Kadane's algorithm)
def max_subarray(nums):
    curr = best = nums[0]
    for n in nums[1:]:
        curr = max(n, curr + n)
        best = max(best, curr)
    return best

# 2. Product of array except self
def product_except_self(nums):
    n = len(nums)
    result = [1] * n
    left = 1
    for i in range(n): result[i] = left; left *= nums[i]
    right = 1
    for i in range(n-1, -1, -1): result[i] *= right; right *= nums[i]
    return result

# 3. Trapping rain water
def trap_rain_water(height):
    lo, hi = 0, len(height)-1
    left_max = right_max = water = 0
    while lo <= hi:
        if height[lo] <= height[hi]:
            if height[lo] >= left_max: left_max = height[lo]
            else: water += left_max - height[lo]
            lo += 1
        else:
            if height[hi] >= right_max: right_max = height[hi]
            else: water += right_max - height[hi]
            hi -= 1
    return water

# 4. Container with most water
def max_water_container(heights):
    lo, hi = 0, len(heights)-1; best = 0
    while lo < hi:
        best = max(best, min(heights[lo], heights[hi]) * (hi-lo))
        if heights[lo] < heights[hi]: lo += 1
        else: hi -= 1
    return best

# Test all
tests = [
    (max_subarray,        [-2,1,-3,4,-1,2,1,-5,4], 6),
    (product_except_self, [1,2,3,4],               [24,12,8,6]),
    (trap_rain_water,     [0,1,0,2,1,0,1,3,2,1,2,1], 6),
    (max_water_container, [1,8,6,2,5,4,8,3,7],     49),
]
for fn, inp, exp in tests:
    r = fn(inp)
    print(f"{'PASS' if r==exp else 'FAIL'} {fn.__name__}({inp[:5]}...) = {r}")'''),
    DIVIDER,

    section(3, "Trees and graphs — 15 problems",
        "Classic tree and graph patterns."),
    *example('''from collections import deque, defaultdict
import heapq

class TreeNode:
    def __init__(self,v,l=None,r=None): self.val=v; self.left=l; self.right=r

# 1. Level order traversal
def level_order(root):
    if not root: return []
    q=deque([root]); result=[]
    while q:
        level=[q.popleft() for _ in range(len(q)+1)]
        result.append([n.val for n in level])
        for n in level:
            if n.left: q.append(n.left)
            if n.right: q.append(n.right)
    return result

# 2. Zigzag level order
def zigzag_level_order(root):
    if not root: return []
    q=deque([root]); result=[]; left_to_right=True
    while q:
        level=[]
        for _ in range(len(q)):
            n=q.popleft()
            level.append(n.val)
            if n.left: q.append(n.left)
            if n.right: q.append(n.right)
        result.append(level if left_to_right else level[::-1])
        left_to_right=not left_to_right
    return result

# 3. Number of islands (BFS)
def num_islands(grid):
    if not grid: return 0
    rows,cols=len(grid),len(grid[0]); count=0
    def bfs(r,c):
        q=deque([(r,c)]); grid[r][c]='0'
        while q:
            r,c=q.popleft()
            for dr,dc in [(0,1),(0,-1),(1,0),(-1,0)]:
                nr,nc=r+dr,c+dc
                if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]=='1':
                    grid[nr][nc]='0'; q.append((nr,nc))
    for r in range(rows):
        for c in range(cols):
            if grid[r][c]=='1': bfs(r,c); count+=1
    return count

# 4. Course schedule (topological sort)
def can_finish(n, prereqs):
    adj=defaultdict(list); indegree=[0]*n
    for a,b in prereqs: adj[b].append(a); indegree[a]+=1
    q=deque(i for i in range(n) if indegree[i]==0); done=0
    while q:
        node=q.popleft(); done+=1
        for nb in adj[node]:
            indegree[nb]-=1
            if indegree[nb]==0: q.append(nb)
    return done==n

# Quick tests
t=TreeNode(3,TreeNode(9),TreeNode(20,TreeNode(15),TreeNode(7)))
print("Level order:", level_order(t))
print("Zigzag:", zigzag_level_order(t))
grid=[['1','1','1','1','0'],['1','1','0','1','0'],['1','1','0','0','0'],['0','0','0','0','0']]
print("Islands:", num_islands(grid))
print("Can finish [[1,0],[0,1]]:", can_finish(2,[[1,0],[0,1]]))'''),
    DIVIDER,

    section(4, "DP, greedy, and design — 20 problems",
        "Harder problems spanning multiple techniques."),
    *example('''from functools import lru_cache

# 1. Word break
def word_break(s, word_dict):
    word_set=set(word_dict); n=len(s); dp=[False]*(n+1); dp[0]=True
    for i in range(1,n+1):
        for j in range(i):
            if dp[j] and s[j:i] in word_set: dp[i]=True; break
    return dp[n]

# 2. Minimum path sum in grid
def min_path_sum(grid):
    rows,cols=len(grid),len(grid[0])
    for r in range(rows):
        for c in range(cols):
            if r==0 and c==0: continue
            elif r==0: grid[r][c]+=grid[r][c-1]
            elif c==0: grid[r][c]+=grid[r-1][c]
            else: grid[r][c]+=min(grid[r-1][c],grid[r][c-1])
    return grid[rows-1][cols-1]

# 3. Jump game
def can_jump(nums):
    max_reach=0
    for i,n in enumerate(nums):
        if i>max_reach: return False
        max_reach=max(max_reach,i+n)
    return True

# 4. Decode ways
def num_decodings(s):
    if not s or s[0]=='0': return 0
    n=len(s); dp=[0]*(n+1); dp[0]=dp[1]=1
    for i in range(2,n+1):
        if s[i-1]!='0': dp[i]+=dp[i-1]
        two=int(s[i-2:i])
        if 10<=two<=26: dp[i]+=dp[i-2]
    return dp[n]

# 5. LRU Cache (mini system design)
class LRUCache:
    def __init__(self,cap):
        from collections import OrderedDict
        self.cap=cap; self.cache=OrderedDict()
    def get(self,key):
        if key not in self.cache: return -1
        self.cache.move_to_end(key); return self.cache[key]
    def put(self,key,val):
        if key in self.cache: self.cache.move_to_end(key)
        self.cache[key]=val
        if len(self.cache)>self.cap: self.cache.popitem(last=False)

# Tests
print("word_break('leetcode',['leet','code']):", word_break("leetcode",["leet","code"]))
print("min_path_sum([[1,3,1],[1,5,1],[4,2,1]]):", min_path_sum([[1,3,1],[1,5,1],[4,2,1]]))
print("can_jump([2,3,1,1,4]):", can_jump([2,3,1,1,4]))
print("num_decodings('12'):", num_decodings("12"))  # 2

lru=LRUCache(3)
for k,v in [(1,1),(2,2),(3,3)]: lru.put(k,v)
lru.get(1); lru.put(4,4)
print("LRU after (1,1)(2,2)(3,3) get(1) put(4,4): get(2)=", lru.get(2), "get(1)=", lru.get(1))'''),
    DIVIDER,

    section(5, "Mock interview problems",
        "Timed practice — try each problem in 20 minutes."),
    *example('''# Problem set — interview-style

# 1. [Medium] Find all anagram substrings
from collections import Counter
def find_anagrams(s, p):
    n,m=len(s),len(p)
    if n<m: return []
    need=Counter(p); window=Counter(s[:m]); result=[]
    if window==need: result.append(0)
    for i in range(1,n-m+1):
        window[s[i-1]]-=1
        if window[s[i-1]]==0: del window[s[i-1]]
        window[s[i+m-1]]+=1
        if window==need: result.append(i)
    return result

# 2. [Medium] Binary tree right side view
from collections import deque
class TreeNode:
    def __init__(self,v,l=None,r=None): self.val=v; self.left=l; self.right=r

def right_side_view(root):
    if not root: return []
    q=deque([root]); result=[]
    while q:
        for i in range(len(q)):
            node=q.popleft()
            if i==0: result.append(node.val)  # last in level
            if node.right: q.append(node.right)
            if node.left: q.append(node.left)
    return result

# 3. [Hard] Median from data stream
import heapq
class MedianFinder:
    def __init__(self): self.lo=[]; self.hi=[]
    def add(self,n):
        heapq.heappush(self.lo,-n)
        if self.hi and -self.lo[0]>self.hi[0]:
            heapq.heappush(self.hi,-heapq.heappop(self.lo))
        if len(self.lo)>len(self.hi)+1:
            heapq.heappush(self.hi,-heapq.heappop(self.lo))
        elif len(self.hi)>len(self.lo):
            heapq.heappush(self.lo,-heapq.heappop(self.hi))
    def median(self):
        if len(self.lo)>len(self.hi): return float(-self.lo[0])
        return (-self.lo[0]+self.hi[0])/2

print("Find anagrams('cbaebabacd','abc'):", find_anagrams("cbaebabacd","abc"))
t=TreeNode(1,TreeNode(2,None,TreeNode(5)),TreeNode(3,None,TreeNode(4)))
print("Right side view:", right_side_view(t))

mf=MedianFinder()
for n in [1,2,3,4,5]:
    mf.add(n); print(f"  Add {n}: median={mf.median()}")'''),

    tricks([
        "Interview framework: clarify → example → brute force → optimize → code → test.",
        "Start with brute force — shows you understand the problem. Then optimize.",
        "Two-pointer and sliding window cover 80% of array problems.",
        "For graph problems: BFS for shortest path, DFS for connectivity/cycle detection.",
        "DP pattern recognition: if problem asks for max/min/count and has overlapping subproblems, try DP.",
    ]),

    facts([
        "Most FAANG interviews test 15-20 specific patterns repeated across thousands of problems.",
        "LeetCode's 'Blind 75' list covers the most common interview patterns — a good starting point.",
        "Reading editorials and multiple solutions teaches more than solving many problems.",
        "Communicating your thought process matters as much as getting the right answer.",
    ]),

    pitfalls([
        "Starting to code without understanding the problem — ask clarifying questions first.",
        "Not testing with edge cases: empty input, single element, all same elements, negatives.",
        "Optimising prematurely — get a working solution first, then improve complexity.",
        "Forgetting to handle the case where the target doesn't exist in search problems.",
    ]),

    *practice(
        warmup=[
            "Two sum — O(n) with hash map.",
            "Valid parentheses — O(n) with stack.",
            "Reverse a linked list — iterative.",
            "Maximum depth of binary tree — recursive.",
        ],
        core=[
            "Longest substring without repeating characters.",
            "Number of islands — BFS/DFS.",
            "Coin change — DP.",
            "Binary search in rotated sorted array.",
            "Merge K sorted lists — heap.",
            "Word search in 2D grid — backtracking.",
        ],
        challenge=[
            "Implement LRU Cache with O(1) get/put.",
            "Design Twitter: post tweet, follow user, get news feed.",
            "Timed mock: solve 3 medium problems in 1 hour.",
            "Find median from data stream (hard).",
            "Trapping rain water — O(n) O(1).",
        ],
    ),
    solutions("""from collections import defaultdict, deque, OrderedDict
import heapq

# Design Twitter (simplified)
class Twitter:
    def __init__(self):
        self.tweets=defaultdict(list)  # user -> [(time,tweetId)]
        self.follows=defaultdict(set)
        self.time=0
    def post_tweet(self,uid,tid):
        self.tweets[uid].append((self.time,tid)); self.time+=1
    def get_news_feed(self,uid):
        heap=[]
        for u in self.follows[uid]|{uid}:
            for t in self.tweets[u][-10:]:
                heapq.heappush(heap,t)
        result=[]; seen=set()
        while heap and len(result)<10:
            t,tid=heapq.heappop(heap)
            if tid not in seen: result.append(tid); seen.add(tid)
        return result[::-1]
    def follow(self,fid,fwid): self.follows[fid].add(fwid)
    def unfollow(self,fid,fwid): self.follows[fid].discard(fwid)

tw=Twitter()
tw.post_tweet(1,5); tw.post_tweet(1,3)
print(tw.get_news_feed(1))  # [3,5]
tw.follow(1,2); tw.post_tweet(2,6)
print(tw.get_news_feed(1))  # [6,3,5]
tw.unfollow(1,2)
print(tw.get_news_feed(1))  # [3,5]

# Trapping rain water O(n) O(1)
def trap(height):
    lo,hi=0,len(height)-1; lmax=rmax=water=0
    while lo<=hi:
        if height[lo]<=height[hi]:
            lmax=max(lmax,height[lo]); water+=lmax-height[lo]; lo+=1
        else:
            rmax=max(rmax,height[hi]); water+=rmax-height[hi]; hi-=1
    return water

print(trap([0,1,0,2,1,0,1,3,2,1,2,1]))  # 6
"""),

    quiz([
        ("Most common interview patterns?", "Two-pointer, sliding window, BFS/DFS, DP (1D/2D), binary search, backtracking, hash map, tree traversal, heap/priority queue, union-find."),
        ("How to identify DP problems?", "Problem asks for max/min/count, has choices to make, and choices affect future options. If brute force is exponential and subproblems overlap, DP applies."),
        ("BFS vs DFS for interview problems?", "BFS: shortest path, level-order, minimum steps. DFS: all paths, connectivity, backtracking. Both O(V+E) — choose based on what you need."),
        ("How to handle edge cases?", "Before coding: empty input, single element, all same, negative numbers, integer overflow. After coding: trace through at least 2 examples including edge cases."),
    ]),

    recap([
        "DSA complete: complexity → arrays → linked lists → trees → graphs → sorting → DP → advanced.",
        "Interview process: clarify → examples → brute force → optimize → code → test.",
        "Pattern recognition: most problems are variations of ~20 core patterns.",
        "Practice > theory: solve 2-3 problems daily, focus on understanding patterns not memorizing solutions.",
    ]),

    md("## Congratulations! 🎉\n\nYou have completed the **full DSA series** — 21 notebooks from complexity analysis through advanced data structures.\n\n**What to do next:**\n- LeetCode Blind 75 list: https://leetcode.com/list/xi4ci4ig/\n- NeetCode 150: https://neetcode.io/practice\n- System Design: Grokking the System Design Interview\n- Mock interviews: Pramp, interviewing.io, LeetCode mock\n\n**Review cycle:**\n1. Easy: make sure you can solve in < 10 min\n2. Medium: 20-25 min with clean code\n3. Hard: 30-45 min or understand the editorial\n\nGood luck with your interviews! 🚀"),
])

print(f"\nDSA Part 3 (lessons 15-20) built in {ROOT.resolve()}")
