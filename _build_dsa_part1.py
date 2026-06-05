"""DSA notebooks Part 1 — lessons 00-07 (roadmap, complexity, arrays, strings, linked lists, stacks, queues, hashing)."""
from _dsa_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 00 — Roadmap
# =============================================================================
build_notebook("00_Roadmap.ipynb", [
    banner("00", "DSA Roadmap",
           "Your complete guide to mastering Data Structures and Algorithms in Python.",
           learn=[
               "Why DSA matters — interviews, performance, problem-solving",
               "Course map: 21 notebooks from basics to advanced",
               "Big-O notation primer",
               "Python built-in complexity cheat sheet",
               "Study strategy and practice resources",
           ]),
    DIVIDER,

    section(1, "Why DSA?",
        "Data Structures and Algorithms are the **foundation** of software engineering:  \n\n"
        "- **Interviews**: FAANG / tier-1 companies test DSA in every technical screen\n"
        "- **Performance**: wrong data structure = 1000x slower code\n"
        "- **Problem solving**: DSA gives you a toolkit to decompose any hard problem\n"
        "- **Code quality**: understanding trade-offs leads to better design decisions"),
    *example('''# The difference data structures make
import time

n = 100_000
data_list = list(range(n))
data_set  = set(range(n))

# Search in list — O(n)
t0 = time.perf_counter()
_ = (n - 1) in data_list
list_time = time.perf_counter() - t0

# Search in set — O(1)
t0 = time.perf_counter()
_ = (n - 1) in data_set
set_time = time.perf_counter() - t0

print(f"List search (O(n)): {list_time*1e6:.1f} µs")
print(f"Set  search (O(1)): {set_time*1e6:.1f} µs")
print(f"Speedup: {list_time/set_time:.0f}x")'''),
    DIVIDER,

    section(2, "Course map",
        "| # | Topic | Difficulty |\n"
        "|---|-------|------------|\n"
        "| 00 | Roadmap & Big-O | Beginner |\n"
        "| 01 | Complexity Analysis | Beginner |\n"
        "| 02 | Arrays & Strings | Beginner |\n"
        "| 03 | Linked Lists | Beginner |\n"
        "| 04 | Stacks & Queues | Beginner |\n"
        "| 05 | Hash Tables | Intermediate |\n"
        "| 06 | Trees | Intermediate |\n"
        "| 07 | Binary Search Trees | Intermediate |\n"
        "| 08 | Heaps & Priority Queues | Intermediate |\n"
        "| 09 | Graphs | Intermediate |\n"
        "| 10 | Graph Algorithms | Intermediate |\n"
        "| 11 | Sorting Algorithms | Intermediate |\n"
        "| 12 | Searching Algorithms | Intermediate |\n"
        "| 13 | Recursion & Backtracking | Advanced |\n"
        "| 14 | Dynamic Programming | Advanced |\n"
        "| 15 | Greedy Algorithms | Advanced |\n"
        "| 16 | Divide & Conquer | Advanced |\n"
        "| 17 | Tries | Advanced |\n"
        "| 18 | Advanced Trees | Advanced |\n"
        "| 19 | Bit Manipulation | Advanced |\n"
        "| 20 | Mega Practice | All levels |"),
    *example('''# Big-O quick reference
complexities = {
    "O(1)":      ("Constant",     "dict lookup, array index, push/pop stack"),
    "O(log n)":  ("Logarithmic",  "binary search, BST ops, heap push/pop"),
    "O(n)":      ("Linear",       "linear search, single loop, list copy"),
    "O(n log n)":("Linearithmic", "merge sort, heap sort, most fast sorts"),
    "O(n^2)":    ("Quadratic",    "bubble/insertion/selection sort, nested loops"),
    "O(2^n)":    ("Exponential",  "subset generation, naive Fibonacci"),
    "O(n!)":     ("Factorial",    "permutations, traveling salesman brute force"),
}
print(f"{'Notation':12s}  {'Name':15s}  Example")
print("-" * 65)
for notation, (name, example) in complexities.items():
    print(f"{notation:12s}  {name:15s}  {example}")'''),
    DIVIDER,

    section(3, "Python built-in complexity",
        "Know these — they come up in every interview."),
    *example('''# Python built-in data structure complexities
print("LIST operations:")
ops_list = [
    ("append(x)",        "O(1) amortised", "add to end"),
    ("pop()",            "O(1)",           "remove from end"),
    ("pop(0) / insert(0,x)", "O(n)",       "remove/insert at front!"),
    ("x in list",        "O(n)",           "linear search"),
    ("list[i]",          "O(1)",           "index access"),
    ("len(list)",        "O(1)",           "stored as attribute"),
    ("list.sort()",      "O(n log n)",     "Timsort"),
    ("list[a:b]",        "O(b-a)",         "slice copies"),
]
for op, complexity, note in ops_list:
    print(f"  {op:25s} {complexity:15s} {note}")

print()
print("DICT / SET operations:")
ops_dict = [
    ("d[key]",    "O(1) average", "hash lookup"),
    ("d[key]=v",  "O(1) average", "hash insert"),
    ("key in d",  "O(1) average", "hash search"),
    ("del d[key]","O(1) average", "hash delete"),
]
for op, complexity, note in ops_dict:
    print(f"  {op:25s} {complexity:15s} {note}")

print()
print("DEQUE operations (collections.deque):")
ops_deque = [
    ("append(x)",       "O(1)", "add to right"),
    ("appendleft(x)",   "O(1)", "add to left"),
    ("pop()",           "O(1)", "remove from right"),
    ("popleft()",       "O(1)", "remove from left — USE for queue, not list!"),
]
for op, complexity, note in ops_deque:
    print(f"  {op:25s} {complexity:6s} {note}")'''),

    tricks([
        "Use `collections.deque` for O(1) popleft — `list.pop(0)` is O(n).",
        "Use `set` or `dict` for O(1) membership testing — `list` is O(n).",
        "Python `list` is a dynamic array — `append` is O(1) amortised, indexing is O(1).",
        "`heapq` gives a min-heap — negate values for max-heap: `heapq.heappush(h, -val)`.",
        "Use `bisect.bisect_left(a, x)` for O(log n) insertion point in sorted list.",
    ]),

    facts([
        "Python's list is implemented as a C array of pointers — O(1) random access.",
        "Python's dict uses open addressing hash tables — average O(1) all ops.",
        "Python's sort (Timsort) was invented by Tim Peters in 2002 — used by many languages.",
        "The `collections` module has OrderedDict, Counter, defaultdict, deque — all O(1) ops.",
    ]),

    pitfalls([
        "Using `list.insert(0, x)` for a queue — it's O(n). Use `collections.deque`.",
        "Treating average-case O(1) dict as guaranteed — hash collisions can degrade to O(n).",
        "Forgetting that list slicing `a[i:j]` copies — it's O(j-i), not O(1).",
    ]),

    *practice(
        warmup=[
            "Print the time complexity of: `x in [1,2,3]`, `x in {1,2,3}`, `d.get('k')`.",
            "Time `list.pop(0)` vs `deque.popleft()` for n=100_000.",
        ],
        core=[
            "Write a function that returns True if any two numbers in a list sum to target — O(n) solution.",
            "Explain why `list.append` is O(1) amortised even though the array sometimes resizes.",
        ],
        challenge=[
            "Benchmark all Python list, set, dict operations for n=1K, 10K, 100K — plot the curves.",
        ],
    ),
    solutions("""import time, collections

# O(n) two-sum with hash set
def two_sum_exists(nums, target):
    seen = set()
    for n in nums:
        if target - n in seen:
            return True
        seen.add(n)
    return False

print(two_sum_exists([2, 7, 11, 15], 9))   # True
print(two_sum_exists([2, 7, 11, 15], 100)) # False

# deque vs list for popleft
n = 50_000
lst = list(range(n))
dq  = collections.deque(range(n))

t0 = time.perf_counter()
for _ in range(1000): lst.insert(0, 0)
list_t = time.perf_counter() - t0

t0 = time.perf_counter()
for _ in range(1000): dq.appendleft(0)
deq_t = time.perf_counter() - t0

print(f"list.insert(0): {list_t*1000:.1f}ms")
print(f"deque.appendleft: {deq_t*1000:.1f}ms")
print(f"Speedup: {list_t/deq_t:.0f}x")
"""),

    quiz([
        ("Time complexity of `x in list`?", "O(n) — Python must scan every element since list is unsorted."),
        ("Time complexity of `x in set`?", "O(1) average — set uses a hash table."),
        ("Why is list.append O(1) amortised?", "Python pre-allocates extra space. Occasional resizes (O(n)) are rare enough that averaged over many appends, each is O(1)."),
        ("Best Python type for a FIFO queue?", "collections.deque — O(1) appendleft and popleft. list.pop(0) is O(n)."),
    ]),

    recap([
        "DSA enables: better interviews, faster code, cleaner design decisions.",
        "Know Python built-in complexities cold: list O(1) append/index, O(n) search/insert-front.",
        "dict/set: O(1) average for all ops — use them for membership testing.",
        "deque: O(1) both ends — always use instead of list for queues.",
    ]),

    next_lesson("01", "Complexity Analysis"),
])


# =============================================================================
# 01 — Complexity Analysis
# =============================================================================
build_notebook("01_Complexity_Analysis.ipynb", [
    banner("01", "Complexity Analysis",
           "Master Big-O, Big-Theta, Space complexity — the language of algorithm efficiency.",
           learn=[
               "Big-O, Big-Omega, Big-Theta definitions",
               "Analysing time complexity from code",
               "Space complexity and auxiliary space",
               "Amortised analysis",
               "Best / average / worst case",
               "Recurrence relations (Master Theorem)",
           ],
           prereq=["Roadmap"]),
    DIVIDER,

    section(1, "Big-O intuition",
        "Big-O describes **how runtime grows** as input grows — we drop constants and lower-order terms.  \n\n"
        "- **O(f(n))**: upper bound — algorithm is *at most* this slow\n"
        "- **Ω(f(n))**: lower bound — algorithm is *at least* this slow\n"
        "- **Θ(f(n))**: tight bound — upper and lower match\n\n"
        "Rules: drop constants, drop lower-order terms, keep only the dominant term."),
    *example('''# Reading Big-O from code

def example_O1(arr):
    return arr[0]           # O(1) — single operation

def example_On(arr):
    total = 0
    for x in arr:           # O(n) — one loop
        total += x
    return total

def example_On2(arr):
    count = 0
    for i in arr:           # O(n^2) — nested loops
        for j in arr:
            count += 1
    return count

def example_Ologn(arr, target):
    lo, hi = 0, len(arr) - 1  # O(log n) — halving search space
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == target: return mid
        elif arr[mid] < target: lo = mid + 1
        else: hi = mid - 1
    return -1

def example_OnLogn(arr):
    return sorted(arr)      # O(n log n) — comparison sort

# Verify empirically
import time, random
sizes = [1000, 2000, 4000, 8000]
print(f"{'n':6s}  {'O(n)':10s}  {'O(n^2)':12s}  {'O(n log n)':12s}")
for n in sizes:
    arr = list(range(n))
    t1 = time.perf_counter(); example_On(arr);    t1 = time.perf_counter() - t1
    t2 = time.perf_counter(); example_On2(arr);   t2 = time.perf_counter() - t2
    t3 = time.perf_counter(); example_OnLogn(arr); t3 = time.perf_counter() - t3
    print(f"{n:6d}  {t1*1000:8.2f}ms  {t2*1000:10.2f}ms  {t3*1000:10.2f}ms")'''),
    DIVIDER,

    section(2, "Analysing loops",
        "Rules for analysing loop complexity:"),
    *example('''# 1. Single loop — O(n)
def single_loop(n):
    for i in range(n):  # n iterations
        pass

# 2. Nested loops — O(n^2) or O(n*m)
def nested_loops(n):
    for i in range(n):      # n
        for j in range(n):  # n
            pass            # total: n*n = O(n^2)

# 3. Loop that halves — O(log n)
def halving_loop(n):
    i = n
    while i > 1:
        i //= 2    # halves each step: n, n/2, n/4 ... 1 = log2(n) steps

# 4. Sequential (not nested) loops — O(n + m) = O(n) if n ~ m
def sequential(n, m):
    for i in range(n):   # O(n)
        pass
    for j in range(m):   # O(m)
        pass
    # Total: O(n + m)

# 5. Loop with inner early exit — still O(n) worst case
def search(arr, target):
    for x in arr:
        if x == target:
            return True   # best case O(1), worst case O(n)
    return False

# Count operations to verify intuition
def count_ops_demo():
    for n in [10, 100, 1000]:
        ops_n   = n
        ops_n2  = n * n
        ops_nln = int(n * (n.bit_length()))  # approx n*log2(n)
        print(f"n={n:5d}  O(n)={ops_n:8d}  O(n^2)={ops_n2:10d}  O(n log n)={ops_nln:10d}")

count_ops_demo()'''),
    DIVIDER,

    section(3, "Space complexity",
        "Space = extra memory your algorithm uses (not counting input).  \n\n"
        "**Auxiliary space**: temporary memory used during execution.  \n"
        "**In-place**: O(1) extra space (modifies input directly)."),
    *example('''import sys

# O(1) space — only scalar variables
def sum_array(arr):
    total = 0           # one variable
    for x in arr:
        total += x
    return total

# O(n) space — new list proportional to input
def double_array(arr):
    return [x * 2 for x in arr]   # n new elements

# O(n) space — recursion stack
def factorial_recursive(n):
    if n <= 1: return 1
    return n * factorial_recursive(n - 1)  # n frames on call stack

# O(log n) space — recursion with halving
def binary_search_recursive(arr, lo, hi, target):
    if lo > hi: return -1
    mid = (lo + hi) // 2
    if arr[mid] == target: return mid
    if arr[mid] < target: return binary_search_recursive(arr, mid+1, hi, target)
    return binary_search_recursive(arr, lo, mid-1, target)
    # log(n) recursive calls on stack

# Measure actual memory
arr = list(range(10_000))
doubled = double_array(arr)

print(f"Original array size : {sys.getsizeof(arr):,} bytes")
print(f"Doubled array size  : {sys.getsizeof(doubled):,} bytes")
print(f"Single int size     : {sys.getsizeof(42)} bytes")
print()
print("Space complexities:")
print("  sum_array:                O(1) space")
print("  double_array:             O(n) space")
print("  factorial_recursive(n):   O(n) stack frames")
print("  binary_search_recursive:  O(log n) stack frames")'''),
    DIVIDER,

    section(4, "Amortised analysis",
        "Some operations are occasionally slow but cheap on average.  \n"
        "Dynamic array append: usually O(1), occasionally O(n) when resizing.  \n"
        "Amortised cost = total cost / number of operations = O(1)."),
    *example('''# Demonstrate dynamic array resizing
import ctypes

class DynamicArray:
    def __init__(self):
        self._n     = 0
        self._cap   = 1
        self._arr   = self._make_array(self._cap)
        self._resizes = 0

    def __len__(self): return self._n

    def append(self, val):
        if self._n == self._cap:
            self._resize(2 * self._cap)   # O(n) resize — but rare
        self._arr[self._n] = val
        self._n += 1

    def _resize(self, new_cap):
        new_arr = self._make_array(new_cap)
        for i in range(self._n):
            new_arr[i] = self._arr[i]
        self._arr = new_arr
        self._cap = new_cap
        self._resizes += 1

    def _make_array(self, cap):
        return (cap * ctypes.py_object)()

da = DynamicArray()
for i in range(64):
    da.append(i)
    if (da._cap & (da._cap - 1)) == 0 and len(da) == da._cap:
        pass  # track capacity doublings

print("Dynamic Array growth pattern:")
da2 = DynamicArray()
prev_cap = 1
for i in range(33):
    da2.append(i)
    if da2._cap != prev_cap:
        print(f"  n={i:3d}: resized to cap={da2._cap}  (copied {da2._cap//2} elements)")
        prev_cap = da2._cap
print(f"Total resizes: {da2._resizes}")
print(f"Total copies across all resizes: ~{sum(2**i for i in range(da2._resizes))} = O(n)")
print(f"Amortised cost per append: O(n)/n = O(1)")'''),
    DIVIDER,

    section(5, "Master Theorem",
        "Solves recurrences of the form **T(n) = a·T(n/b) + f(n)**  \n\n"
        "- **Case 1**: f(n) = O(n^(log_b a - ε)) → T(n) = Θ(n^(log_b a))\n"
        "- **Case 2**: f(n) = Θ(n^(log_b a)) → T(n) = Θ(n^(log_b a) · log n)\n"
        "- **Case 3**: f(n) = Ω(n^(log_b a + ε)) → T(n) = Θ(f(n))"),
    *example('''import math

def master_theorem(a, b, k, p=0):
    """
    T(n) = a*T(n/b) + n^k * log^p(n)
    Returns the Big-Theta result.
    """
    log_b_a = math.log(a, b)
    print(f"T(n) = {a}*T(n/{b}) + n^{k}")
    print(f"  log_{b}({a}) = {log_b_a:.3f}")

    if k < log_b_a:
        print(f"  Case 1: work dominated by recursion -> Theta(n^{log_b_a:.2f})")
    elif abs(k - log_b_a) < 1e-9:
        print(f"  Case 2: work balanced -> Theta(n^{k} * log n)")
    else:
        print(f"  Case 3: work dominated by combining -> Theta(n^{k})")
    print()

# Common algorithm recurrences
examples = [
    (2, 2, 1, "Merge Sort: T(n) = 2T(n/2) + O(n)"),
    (1, 2, 0, "Binary Search: T(n) = T(n/2) + O(1)"),
    (2, 2, 0, "Tree traversal: T(n) = 2T(n/2) + O(1)"),
    (4, 2, 2, "Strassen-like: T(n) = 4T(n/2) + O(n^2)"),
    (7, 2, 2, "Strassen Matrix Multiply: T(n) = 7T(n/2) + O(n^2)"),
]
for a, b, k, desc in examples:
    print(f"--- {desc} ---")
    master_theorem(a, b, k)'''),

    tricks([
        "Drop constants and lower-order terms: O(3n + 5) = O(n), O(n^2 + n) = O(n^2).",
        "Consecutive statements: add complexities. Nested: multiply.",
        "Recursion tree: draw the tree, count levels and work per level.",
        "When in doubt: count the inner-most operation and express in terms of n.",
        "`sys.setrecursionlimit(10000)` for deep recursion in Python (default is 1000).",
    ]),

    facts([
        "Big-O was introduced by number theorist Paul Bachmann in 1894.",
        "Timsort (Python's sort) is O(n log n) worst case but O(n) on nearly-sorted data.",
        "Binary search was formally published in 1946 but the first bug-free implementation took until 1962.",
        "Python function calls are expensive (~50ns) — recursive algorithms have high constant factors.",
    ]),

    pitfalls([
        "Confusing best-case with average-case — Big-O usually means worst case in interviews.",
        "Forgetting recursion stack space — recursive DFS on n nodes uses O(n) space.",
        "Assuming O(1) dict operations are always fast — large dicts can have cache misses.",
        "Not accounting for string concatenation in loops — `s += x` in Python is O(n) per step (use ''.join).",
    ]),

    *practice(
        warmup=[
            "Determine the time complexity of a function with 3 nested loops each running n times.",
            "What is the space complexity of `sorted(arr)`?",
        ],
        core=[
            "Write and analyse: find all pairs in an array that sum to k — give O(n) and O(n^2) solutions.",
            "Analyse the recursion T(n) = 2T(n/2) + O(n) using the Master Theorem.",
            "Write a function to count how many times the inner statement runs in: `for i in range(n): for j in range(i): pass`",
        ],
        challenge=[
            "Profile bubble sort vs merge sort for n=100,1000,10000 — plot and verify O(n^2) vs O(n log n).",
            "Implement a dynamic array with amortised O(1) append — track and report total copies made.",
        ],
    ),
    solutions("""import time, math

# Two-sum: O(n^2) vs O(n)
def two_sum_n2(nums, k):
    for i in range(len(nums)):
        for j in range(i+1, len(nums)):
            if nums[i]+nums[j]==k: return (nums[i],nums[j])

def two_sum_n(nums, k):
    seen=set()
    for x in nums:
        if k-x in seen: return (k-x,x)
        seen.add(x)

import random
nums=random.sample(range(1000),100); target=nums[0]+nums[1]
print(two_sum_n2(nums,target))
print(two_sum_n(nums,target))

# Inner loop count
def count_inner(n):
    count=0
    for i in range(n):
        for j in range(i):
            count+=1
    return count
# = 0+1+2+...+(n-1) = n*(n-1)/2 = O(n^2)
for n in [5,10,100]: print(f"n={n}: ops={count_inner(n)}, formula={n*(n-1)//2}")

# Bubble vs merge sort timing
def bubble(a):
    a=a[:]
    for i in range(len(a)):
        for j in range(len(a)-1-i):
            if a[j]>a[j+1]: a[j],a[j+1]=a[j+1],a[j]
    return a

import random
for n in [100,1000,5000]:
    arr=random.sample(range(n*2),n)
    t1=time.perf_counter(); bubble(arr); t1=time.perf_counter()-t1
    t2=time.perf_counter(); sorted(arr); t2=time.perf_counter()-t2
    print(f"n={n:5d}: bubble={t1*1000:.1f}ms  timsort={t2*1000:.3f}ms  ratio={t1/t2:.0f}x")
"""),

    quiz([
        ("O(n + n^2) simplifies to?", "O(n^2) — drop the lower-order term n."),
        ("Space complexity of recursive Fibonacci?", "O(n) — n frames on the call stack at maximum depth."),
        ("What does amortised O(1) mean for list.append?", "Averaged over many operations, each append costs O(1) even though occasional resizes cost O(n)."),
        ("Master Theorem for T(n) = 2T(n/2) + O(n)?", "Case 2 — T(n) = Θ(n log n). This is the complexity of merge sort."),
    ]),

    recap([
        "Big-O: drop constants and lower-order terms — focus on dominant growth rate.",
        "Loops: single=O(n), nested=O(n^2), halving=O(log n), sequential=add.",
        "Space: extra memory used — recursion adds O(depth) stack frames.",
        "Amortised: total cost / operations — list.append is O(1) amortised despite resizes.",
    ]),

    next_lesson("02", "Arrays and Strings"),
])


# =============================================================================
# 02 — Arrays and Strings
# =============================================================================
build_notebook("02_Arrays_Strings.ipynb", [
    banner("02", "Arrays and Strings",
           "Two-pointer, sliding window, prefix sums — the core of 90% of array problems.",
           learn=[
               "Python list as array — indexing, slicing, mutation",
               "Two-pointer technique",
               "Sliding window — fixed and variable size",
               "Prefix sums and difference arrays",
               "String manipulation patterns",
               "Key interview patterns: subarray, subsequence, rotation",
           ],
           prereq=["Complexity Analysis"]),
    DIVIDER,

    section(1, "Python arrays — fundamentals",
        "Python `list` is a **dynamic array** — contiguous memory, O(1) random access."),
    *example('''# Array fundamentals
arr = [10, 20, 30, 40, 50]

# Indexing and slicing — O(1) and O(k)
print(f"arr[0]   = {arr[0]}")       # first
print(f"arr[-1]  = {arr[-1]}")      # last
print(f"arr[1:3] = {arr[1:3]}")     # slice (copies!)
print(f"arr[::-1]= {arr[::-1]}")    # reverse (copies!)
print()

# Common operations and their complexity
import time

n = 10_000
a = list(range(n))

ops = {
    "a[5000]":           lambda: a[5000],
    "a.append(x)":       lambda: a.append(0),
    "a.pop()":           lambda: a.pop(),
    "len(a)":            lambda: len(a),
    "a.count(5000)":     lambda: a.count(5000),
    "5000 in a":         lambda: 5000 in a,
    "a.index(5000)":     lambda: a.index(5000),
}

for desc, fn in ops.items():
    t = time.perf_counter()
    for _ in range(100): fn()
    t = (time.perf_counter() - t) / 100
    print(f"  {desc:25s}: {t*1e6:.2f} µs")'''),
    DIVIDER,

    section(2, "Two-pointer technique",
        "Use two pointers moving toward each other (or in the same direction) to solve O(n^2) problems in O(n)."),
    *example('''# Two-pointer patterns

# Pattern 1: Opposite ends — check pair condition
def two_sum_sorted(arr, target):
    """Find pair summing to target in SORTED array. O(n) time, O(1) space."""
    lo, hi = 0, len(arr) - 1
    while lo < hi:
        s = arr[lo] + arr[hi]
        if s == target:   return (lo, hi)
        elif s < target:  lo += 1
        else:             hi -= 1
    return None

arr = sorted([2, 7, 11, 15, 3, 6])
print(f"Array: {arr}")
idx = two_sum_sorted(arr, 9)
print(f"Pair summing to 9: indices {idx} -> values {arr[idx[0]], arr[idx[1]]}")
print()

# Pattern 2: Same direction — slow/fast pointers
def remove_duplicates_inplace(arr):
    """Remove duplicates from sorted array in-place. Return new length. O(n) O(1)."""
    if not arr: return 0
    write = 1                    # slow pointer (write position)
    for read in range(1, len(arr)):  # fast pointer
        if arr[read] != arr[read - 1]:
            arr[write] = arr[read]
            write += 1
    return write

arr = [1, 1, 2, 3, 3, 3, 4, 5, 5]
length = remove_duplicates_inplace(arr)
print(f"Remove duplicates: {arr[:length]}  (new length={length})")
print()

# Pattern 3: Palindrome check
def is_palindrome(s):
    """O(n) time, O(1) space."""
    lo, hi = 0, len(s) - 1
    while lo < hi:
        if s[lo] != s[hi]: return False
        lo += 1; hi -= 1
    return True

for s in ["racecar", "hello", "abcba", "a"]:
    print(f"  is_palindrome({s!r}) = {is_palindrome(s)}")'''),
    DIVIDER,

    section(3, "Sliding window",
        "Maintain a window of elements — expand/contract instead of recomputing from scratch."),
    *example('''# Sliding window patterns

# Fixed window — max sum of k consecutive elements
def max_sum_subarray(arr, k):
    """O(n) time, O(1) space."""
    n = len(arr)
    if n < k: return None
    window_sum = sum(arr[:k])
    max_sum    = window_sum
    for i in range(k, n):
        window_sum += arr[i] - arr[i - k]   # add new, remove old
        max_sum = max(max_sum, window_sum)
    return max_sum

arr = [2, 1, 5, 1, 3, 2]
print(f"Max sum of 3 consecutive: {max_sum_subarray(arr, 3)}")  # 9
print()

# Variable window — longest substring without repeating chars
def longest_unique_substring(s):
    """O(n) time, O(min(n,alpha)) space."""
    char_index = {}
    max_len = 0
    lo = 0
    for hi, c in enumerate(s):
        if c in char_index and char_index[c] >= lo:
            lo = char_index[c] + 1  # shrink window
        char_index[c] = hi
        max_len = max(max_len, hi - lo + 1)
    return max_len

for s in ["abcabcbb", "bbbbb", "pwwkew", "dvdf"]:
    print(f"  longest_unique({s!r}) = {longest_unique_substring(s)}")
print()

# Variable window — minimum window containing all chars of t
def min_window_substring(s, t):
    """O(n) time, O(|t|) space."""
    from collections import Counter
    need  = Counter(t)
    have  = {}
    formed = 0
    required = len(need)
    lo = 0
    best = ""
    for hi, c in enumerate(s):
        have[c] = have.get(c, 0) + 1
        if c in need and have[c] == need[c]:
            formed += 1
        while formed == required:
            window = s[lo:hi+1]
            if not best or len(window) < len(best):
                best = window
            lc = s[lo]
            have[lc] -= 1
            if lc in need and have[lc] < need[lc]:
                formed -= 1
            lo += 1
    return best

print(f"Min window ('ADOBECODEBANC', 'ABC') = {min_window_substring('ADOBECODEBANC', 'ABC')!r}")'''),
    DIVIDER,

    section(4, "Prefix sums",
        "Pre-compute cumulative sums for O(1) range queries."),
    *example('''# Prefix sum patterns

def build_prefix(arr):
    prefix = [0] * (len(arr) + 1)
    for i, x in enumerate(arr):
        prefix[i + 1] = prefix[i] + x
    return prefix

def range_sum(prefix, lo, hi):
    """Sum of arr[lo..hi] inclusive. O(1)."""
    return prefix[hi + 1] - prefix[lo]

arr = [3, 1, 4, 1, 5, 9, 2, 6]
prefix = build_prefix(arr)
print(f"Array : {arr}")
print(f"Prefix: {prefix}")
print(f"Sum [1..4] = {range_sum(prefix, 1, 4)}")   # 1+4+1+5 = 11
print(f"Sum [0..7] = {range_sum(prefix, 0, 7)}")   # total
print()

# Count subarrays with sum k (prefix + hash map)
def subarray_sum_equals_k(arr, k):
    """O(n) time, O(n) space."""
    count    = 0
    curr_sum = 0
    seen     = {0: 1}   # prefix sum -> count
    for x in arr:
        curr_sum += x
        count += seen.get(curr_sum - k, 0)
        seen[curr_sum] = seen.get(curr_sum, 0) + 1
    return count

print(f"Subarrays summing to 2 in [1,1,1]: {subarray_sum_equals_k([1,1,1], 2)}")  # 2
print(f"Subarrays summing to 3 in [1,2,3]: {subarray_sum_equals_k([1,2,3], 3)}")  # 2
print()

# 2D prefix sum
def build_2d_prefix(matrix):
    rows, cols = len(matrix), len(matrix[0])
    pre = [[0]*(cols+1) for _ in range(rows+1)]
    for r in range(rows):
        for c in range(cols):
            pre[r+1][c+1] = matrix[r][c] + pre[r][c+1] + pre[r+1][c] - pre[r][c]
    return pre

mat = [[3,0,1,4],[5,6,3,2],[1,2,0,1],[4,3,2,1]]
pre2d = build_2d_prefix(mat)
# sum of rectangle (1,1) to (2,2)
r1,c1,r2,c2 = 1,1,2,2
rect_sum = pre2d[r2+1][c2+1] - pre2d[r1][c2+1] - pre2d[r2+1][c1] + pre2d[r1][c1]
print(f"2D rect sum ({r1},{c1}) to ({r2},{c2}) = {rect_sum}")'''),
    DIVIDER,

    section(5, "String patterns",
        "Key string algorithm patterns for interviews."),
    *example('''from collections import Counter

# Anagram check — O(n)
def is_anagram(s, t):
    return Counter(s) == Counter(t)

# Group anagrams — O(n * k log k)
def group_anagrams(strs):
    groups = {}
    for s in strs:
        key = tuple(sorted(s))
        groups.setdefault(key, []).append(s)
    return list(groups.values())

print("Anagram groups:", group_anagrams(["eat","tea","tan","ate","nat","bat"]))
print()

# KMP pattern matching — O(n + m)
def kmp_search(text, pattern):
    """Returns all starting indices of pattern in text."""
    def build_lps(p):
        lps = [0] * len(p)
        length = 0; i = 1
        while i < len(p):
            if p[i] == p[length]:
                length += 1; lps[i] = length; i += 1
            elif length:
                length = lps[length - 1]
            else:
                lps[i] = 0; i += 1
        return lps

    lps = build_lps(pattern)
    result = []
    i = j = 0
    while i < len(text):
        if text[i] == pattern[j]:
            i += 1; j += 1
        if j == len(pattern):
            result.append(i - j)
            j = lps[j - 1]
        elif i < len(text) and text[i] != pattern[j]:
            if j: j = lps[j - 1]
            else: i += 1
    return result

text = "AABAACAADAABAABA"
print(f"KMP search pattern 'AABA' in '{text}':")
print(f"  Found at indices: {kmp_search(text, 'AABA')}")
print()

# Rabin-Karp rolling hash — O(n + m) average
def rabin_karp(text, pattern):
    n, m = len(text), len(pattern)
    if m > n: return []
    BASE, MOD = 31, 10**9 + 9
    def poly_hash(s):
        h = 0
        for c in s: h = (h * BASE + ord(c) - ord('a') + 1) % MOD
        return h
    ph = poly_hash(pattern)
    power = pow(BASE, m-1, MOD)
    h = poly_hash(text[:m])
    result = []
    if h == ph and text[:m] == pattern: result.append(0)
    for i in range(1, n - m + 1):
        h = (h - (ord(text[i-1]) - ord('a') + 1) * power) % MOD
        h = (h * BASE + ord(text[i+m-1]) - ord('a') + 1) % MOD
        if h == ph and text[i:i+m] == pattern: result.append(i)
    return result

text2 = "abcabcabc"
print(f"Rabin-Karp 'abc' in '{text2}': {rabin_karp(text2, 'abc')}")'''),

    tricks([
        "Two-pointer on SORTED array: move lo right if sum too small, hi left if too big.",
        "Sliding window: expand right always; shrink left only when constraint violated.",
        "Prefix sum + hash map: solve 'subarray sum = k' in O(n) — classic pattern.",
        "`arr[::-1]` reverses in O(n) — but creates a copy. Use `arr.reverse()` for in-place.",
        "String anagram: sort both -> O(k log k) or Counter compare -> O(k).",
    ]),

    facts([
        "Python strings are immutable — every concatenation creates a new object.",
        "CPython over-allocates list memory by ~12.5% to amortise future appends.",
        "KMP was published in 1977 by Knuth, Morris, and Pratt — O(n+m) string search.",
        "Python's `in` operator on strings uses a variant of Boyer-Moore-Horspool internally.",
    ]),

    pitfalls([
        "String concatenation in loop: `s += x` is O(n^2) total. Use `''.join(parts)`.",
        "Modifying a list while iterating over it — causes skipped elements.",
        "Off-by-one in sliding window: `arr[lo:hi+1]` vs `arr[lo:hi]` — be explicit.",
        "Forgetting that Python slice `a[i:j]` copies — O(j-i) space and time.",
    ]),

    *practice(
        warmup=[
            "Write two_sum returning indices for an unsorted array — O(n) with hash map.",
            "Check if two strings are anagrams — O(n) solution.",
            "Reverse an array in-place using two-pointer — O(n) time, O(1) space.",
        ],
        core=[
            "Sliding window: find the longest subarray with sum <= k.",
            "Prefix sum: count subarrays with sum divisible by k.",
            "Two-pointer: find all triplets in sorted array summing to 0 (3Sum).",
            "String: find all permutations of pattern p in string s.",
        ],
        challenge=[
            "Implement Rabin-Karp rolling hash for pattern matching from scratch.",
            "Find the minimum number of swaps to group all 1s together in a circular array.",
            "Longest substring with at most k distinct characters — sliding window.",
        ],
    ),
    solutions("""from collections import Counter, defaultdict

# Two-sum with indices
def two_sum(nums, target):
    seen={}
    for i,n in enumerate(nums):
        if target-n in seen: return [seen[target-n],i]
        seen[n]=i
print(two_sum([2,7,11,15],9))  # [0,1]

# Anagram
def anagram(s,t): return Counter(s)==Counter(t)
print(anagram('anagram','nagaram'), anagram('rat','car'))

# Reverse in-place
def reverse(arr):
    lo,hi=0,len(arr)-1
    while lo<hi: arr[lo],arr[hi]=arr[hi],arr[lo]; lo+=1; hi-=1
a=[1,2,3,4,5]; reverse(a); print(a)

# Sliding window: longest subarray sum <= k
def max_len_sum_le_k(arr,k):
    lo=curr=best=0
    for hi,x in enumerate(arr):
        curr+=x
        while curr>k: curr-=arr[lo]; lo+=1
        best=max(best,hi-lo+1)
    return best
print(max_len_sum_le_k([2,1,5,1,3,2],7))  # 4

# Prefix sum divisible by k
def count_div_k(arr,k):
    seen={0:1}; curr=0; count=0
    for x in arr:
        curr=(curr+x)%k
        count+=seen.get(curr,0)
        seen[curr]=seen.get(curr,0)+1
    return count
print(count_div_k([4,5,0,-2,-3,1],5))  # 7

# 3Sum
def three_sum(nums):
    nums.sort(); res=[]
    for i in range(len(nums)-2):
        if i>0 and nums[i]==nums[i-1]: continue
        lo,hi=i+1,len(nums)-1
        while lo<hi:
            s=nums[i]+nums[lo]+nums[hi]
            if s==0: res.append([nums[i],nums[lo],nums[hi]]); lo+=1; hi-=1
            elif s<0: lo+=1
            else: hi-=1
    return res
print(three_sum([-1,0,1,2,-1,-4]))
"""),

    quiz([
        ("Two-pointer requires sorted input?", "For opposite-direction two-pointer (like two-sum in sorted array), yes. For same-direction (slow/fast), no sorting needed."),
        ("Sliding window time complexity?", "O(n) — each element is added and removed at most once."),
        ("Prefix sum range query complexity?", "O(1) query after O(n) preprocessing. Total: O(n + q) for q queries vs O(n*q) naive."),
        ("Why is string concat in a loop O(n^2)?", "Each += creates a new string of length i — total copies: 1+2+...+n = n(n+1)/2 = O(n^2). Use list + join."),
    ]),

    recap([
        "Two-pointer: O(n) solution to O(n^2) pair/partition problems — works on sorted arrays.",
        "Sliding window: maintain running state — O(n) for range-query style problems.",
        "Prefix sum: O(n) preprocess → O(1) range queries — transform and conquer.",
        "String patterns: KMP/Rabin-Karp for pattern matching; Counter for anagrams.",
    ]),

    next_lesson("03", "Linked Lists"),
])


# =============================================================================
# 03 — Linked Lists
# =============================================================================
build_notebook("03_Linked_Lists.ipynb", [
    banner("03", "Linked Lists",
           "Singly and doubly linked lists — pointers, in-place manipulation, fast+slow technique.",
           learn=[
               "Singly and doubly linked list implementation",
               "Common operations: insert, delete, search, reverse",
               "Fast and slow pointer (Floyd's cycle detection)",
               "Merging and reordering lists",
               "LRU cache with doubly linked list + dict",
           ],
           prereq=["Arrays and Strings"]),
    DIVIDER,

    section(1, "Linked list basics",
        "A linked list stores elements in **nodes** — each node holds data + pointer to next.  \n\n"
        "| Feature | Array | Linked List |\n"
        "|---------|-------|-------------|\n"
        "| Random access | O(1) | O(n) |\n"
        "| Insert at front | O(n) | O(1) |\n"
        "| Insert at back | O(1)* | O(n) singly / O(1) with tail |\n"
        "| Delete (by value) | O(n) | O(n) |\n"
        "| Memory | Contiguous | Scattered (extra pointer) |"),
    *example('''class ListNode:
    def __init__(self, val=0, next=None):
        self.val  = val
        self.next = next
    def __repr__(self):
        return f"ListNode({self.val})"

class LinkedList:
    def __init__(self):
        self.head = None
        self.size = 0

    def append(self, val):
        node = ListNode(val)
        if not self.head:
            self.head = node
        else:
            curr = self.head
            while curr.next:
                curr = curr.next
            curr.next = node
        self.size += 1

    def prepend(self, val):
        self.head = ListNode(val, self.head)
        self.size += 1

    def delete(self, val):
        if not self.head: return
        if self.head.val == val:
            self.head = self.head.next; self.size -= 1; return
        curr = self.head
        while curr.next:
            if curr.next.val == val:
                curr.next = curr.next.next; self.size -= 1; return
            curr = curr.next

    def to_list(self):
        result, curr = [], self.head
        while curr: result.append(curr.val); curr = curr.next
        return result

ll = LinkedList()
for v in [1, 2, 3, 4, 5]: ll.append(v)
print("After appending 1-5:", ll.to_list())
ll.prepend(0)
print("After prepend 0    :", ll.to_list())
ll.delete(3)
print("After delete 3     :", ll.to_list())
print(f"Size: {ll.size}")'''),
    DIVIDER,

    section(2, "Reverse a linked list",
        "Classic interview question — iterative O(1) space, recursive O(n) space."),
    *example('''def make_list(values):
    dummy = ListNode(0)
    curr  = dummy
    for v in values: curr.next = ListNode(v); curr = curr.next
    return dummy.next

def list_to_arr(head):
    r = []
    while head: r.append(head.val); head = head.next
    return r

class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val; self.next = next

def make_list(values):
    dummy = ListNode(); curr = dummy
    for v in values: curr.next = ListNode(v); curr = curr.next
    return dummy.next

def list_to_arr(head):
    r = []; curr = head
    while curr: r.append(curr.val); curr = curr.next
    return r

# Iterative reverse — O(n) time, O(1) space
def reverse_iterative(head):
    prev, curr = None, head
    while curr:
        nxt        = curr.next
        curr.next  = prev
        prev       = curr
        curr       = nxt
    return prev

# Recursive reverse — O(n) time, O(n) space
def reverse_recursive(head):
    if not head or not head.next: return head
    new_head = reverse_recursive(head.next)
    head.next.next = head
    head.next      = None
    return new_head

lst = make_list([1, 2, 3, 4, 5])
print("Original :", list_to_arr(lst))
rev1 = reverse_iterative(lst)
print("Reversed :", list_to_arr(rev1))
rev2 = reverse_recursive(rev1)
print("Re-reversed:", list_to_arr(rev2))'''),
    DIVIDER,

    section(3, "Fast and slow pointers",
        "Two pointers moving at different speeds — detect cycles, find midpoint, kth from end."),
    *example('''class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val; self.next = next

# Floyd's Cycle Detection — O(n) time, O(1) space
def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast: return True
    return False

def find_cycle_start(head):
    """Returns node where cycle begins, or None."""
    slow = fast = head
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
        if slow is fast:
            # move one pointer to head, advance both at speed 1
            slow = head
            while slow is not fast:
                slow = slow.next; fast = fast.next
            return slow
    return None

# Create a cycle: 1->2->3->4->5->3 (cycle at node 3)
nodes = [ListNode(i) for i in range(6)]
for i in range(4): nodes[i].next = nodes[i+1]
nodes[4].next = nodes[2]  # cycle back to node with val=2
print(f"Has cycle: {has_cycle(nodes[0])}")
start = find_cycle_start(nodes[0])
print(f"Cycle starts at value: {start.val}")
print()

# Find middle node — O(n) time, O(1) space
def find_middle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
    return slow

def make_list(vals):
    dummy = ListNode(); curr = dummy
    for v in vals: curr.next = ListNode(v); curr = curr.next
    return dummy.next

for vals in [[1,2,3,4,5], [1,2,3,4]]:
    mid = find_middle(make_list(vals))
    print(f"Middle of {vals} = {mid.val}")

# Kth node from end
def kth_from_end(head, k):
    fast = slow = head
    for _ in range(k): fast = fast.next
    while fast: slow = slow.next; fast = fast.next
    return slow

lst = make_list([1,2,3,4,5])
print(f"2nd from end of [1..5]: {kth_from_end(lst, 2).val}")'''),
    DIVIDER,

    section(4, "Merge and reorder",
        "Merge sorted lists, reorder, and partition operations."),
    *example('''class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val; self.next = next

def make_list(vals):
    dummy = ListNode(); curr = dummy
    for v in vals: curr.next = ListNode(v); curr = curr.next
    return dummy.next

def list_to_arr(head):
    r=[]; curr=head
    while curr: r.append(curr.val); curr=curr.next
    return r

# Merge two sorted lists — O(n+m) time, O(1) space
def merge_sorted(l1, l2):
    dummy = ListNode()
    curr  = dummy
    while l1 and l2:
        if l1.val <= l2.val: curr.next = l1; l1 = l1.next
        else:                curr.next = l2; l2 = l2.next
        curr = curr.next
    curr.next = l1 or l2
    return dummy.next

l1 = make_list([1,3,5,7])
l2 = make_list([2,4,6,8])
merged = merge_sorted(l1, l2)
print("Merged sorted lists:", list_to_arr(merged))

# Reorder list: L0->L1->...->Ln-2->Ln-1
# becomes     : L0->Ln-1->L1->Ln-2->...
def reorder_list(head):
    if not head: return
    # Step 1: find mid
    slow = fast = head
    while fast and fast.next: slow = slow.next; fast = fast.next.next
    # Step 2: reverse second half
    prev, curr = None, slow.next
    slow.next = None
    while curr:
        nxt = curr.next; curr.next = prev; prev = curr; curr = nxt
    # Step 3: merge
    l1, l2 = head, prev
    while l2:
        n1, n2   = l1.next, l2.next
        l1.next  = l2; l2.next = n1
        l1, l2   = n1, n2

lst = make_list([1,2,3,4,5])
reorder_list(lst)
print("Reordered list:", list_to_arr(lst))  # [1,5,2,4,3]'''),
    DIVIDER,

    section(5, "LRU Cache",
        "Doubly linked list + dictionary = O(1) get and put for Least Recently Used cache."),
    *example('''class LRUNode:
    def __init__(self, key=0, val=0):
        self.key = key; self.val = val
        self.prev = self.next = None

class LRUCache:
    """O(1) get and put using doubly linked list + hash map."""
    def __init__(self, capacity):
        self.cap  = capacity
        self.map  = {}
        # Sentinels — head=LRU, tail=MRU
        self.head = LRUNode(); self.tail = LRUNode()
        self.head.next = self.tail; self.tail.prev = self.head

    def _remove(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev

    def _insert_tail(self, node):
        prev = self.tail.prev
        prev.next = node; node.prev = prev
        node.next = self.tail; self.tail.prev = node

    def get(self, key):
        if key not in self.map: return -1
        node = self.map[key]
        self._remove(node); self._insert_tail(node)  # move to MRU
        return node.val

    def put(self, key, value):
        if key in self.map:
            self._remove(self.map[key])
        node = LRUNode(key, value)
        self.map[key] = node; self._insert_tail(node)
        if len(self.map) > self.cap:
            lru = self.head.next          # evict LRU
            self._remove(lru); del self.map[lru.key]

cache = LRUCache(3)
for k, v in [(1,1),(2,2),(3,3)]: cache.put(k, v)
print(f"get(1)={cache.get(1)}")   # 1 (now most recently used)
cache.put(4, 4)                   # evicts key 2 (LRU)
print(f"get(2)={cache.get(2)}")   # -1 (evicted)
print(f"get(3)={cache.get(3)}")   # 3
print(f"get(4)={cache.get(4)}")   # 4'''),

    tricks([
        "Always use a dummy head node — simplifies edge cases (empty list, single node).",
        "Fast+slow pointer: when fast reaches end, slow is at the middle.",
        "LRU cache: doubly linked list (for O(1) remove) + dict (for O(1) lookup).",
        "Reversing in-place: `prev, curr, nxt` — three variables, one pass.",
        "Detect cycle: Floyd's — if they meet, move one to head, advance both by 1 to find start.",
    ]),

    facts([
        "Python's `collections.OrderedDict` implements an LRU cache internally — use `functools.lru_cache` for function memoisation.",
        "Doubly linked lists power many OS schedulers and browser history implementations.",
        "Floyd's cycle detection was published in 1967 — also called the 'tortoise and hare' algorithm.",
        "Python's `deque` is implemented as a doubly linked list of fixed-size blocks.",
    ]),

    pitfalls([
        "Forgetting to update `size` counter after insert/delete operations.",
        "Losing the rest of the list by overwriting `curr.next` before saving it.",
        "Off-by-one in kth-from-end: advance fast k times (not k-1) for 1-indexed.",
        "Returning `head` after reverse when head changed — always return `prev` after reversal.",
    ]),

    *practice(
        warmup=[
            "Implement a LinkedList with append, prepend, delete, and to_list.",
            "Reverse a linked list iteratively.",
            "Find the middle of a linked list using fast/slow pointers.",
        ],
        core=[
            "Detect if a linked list has a cycle — return start of cycle.",
            "Merge k sorted linked lists — O(n log k) using a min-heap.",
            "Check if a linked list is a palindrome — O(n) time, O(1) space.",
            "Remove the nth node from the end in one pass.",
        ],
        challenge=[
            "Implement LRU Cache with O(1) get and put.",
            "Sort a linked list in O(n log n) using merge sort.",
            "Flatten a multi-level doubly linked list.",
        ],
    ),
    solutions("""import heapq

class ListNode:
    def __init__(self, val=0, next=None): self.val=val; self.next=next
    def __lt__(self, other): return self.val < other.val

def make_list(vals):
    d=ListNode(); c=d
    for v in vals: c.next=ListNode(v); c=c.next
    return d.next

def to_arr(head):
    r=[]; c=head
    while c: r.append(c.val); c=c.next
    return r

# Palindrome check O(n) O(1)
def is_palindrome(head):
    slow=fast=head
    while fast and fast.next: slow=slow.next; fast=fast.next.next
    prev=None; curr=slow
    while curr: nxt=curr.next; curr.next=prev; prev=curr; curr=nxt
    l,r=head,prev
    while r:
        if l.val!=r.val: return False
        l=l.next; r=r.next
    return True

for vals in [[1,2,2,1],[1,2,3,2,1],[1,2,3]]:
    print(f"palindrome {vals}: {is_palindrome(make_list(vals))}")

# Merge k sorted lists
def merge_k(lists):
    heap=[]; dummy=ListNode(); curr=dummy
    for i,h in enumerate(lists):
        if h: heapq.heappush(heap,h)
    while heap:
        node=heapq.heappop(heap)
        curr.next=node; curr=curr.next
        if node.next: heapq.heappush(heap,node.next)
    return dummy.next

k_lists=[make_list([1,4,7]),make_list([2,5,8]),make_list([3,6,9])]
print('merge k:', to_arr(merge_k(k_lists)))

# Remove nth from end
def remove_nth(head,n):
    dummy=ListNode(0,head); fast=slow=dummy
    for _ in range(n+1): fast=fast.next
    while fast: slow=slow.next; fast=fast.next
    slow.next=slow.next.next
    return dummy.next

lst=make_list([1,2,3,4,5])
print('remove 2nd from end:', to_arr(remove_nth(lst,2)))
"""),

    quiz([
        ("Why use a dummy head node?", "Avoids special-casing head deletion — all nodes have a predecessor, simplifying insert/delete code."),
        ("Floyd's cycle detection — why does it work?", "Fast pointer moves 2x speed. If cycle exists, they enter it and fast 'laps' slow inside the cycle — guaranteed to meet."),
        ("LRU cache time complexity?", "O(1) for both get and put — hash map for O(1) lookup, doubly linked list for O(1) insert/remove anywhere."),
        ("Merge sort on linked list vs array?", "Linked list merge sort is O(n log n) time, O(log n) space. Unlike arrays, merging is O(1) extra space since we just relink pointers."),
    ]),

    recap([
        "Linked list: O(1) insert at front, O(n) random access — complement to arrays.",
        "Dummy head: always use — eliminates head-deletion edge cases.",
        "Fast/slow pointers: mid-point, cycle detection, kth from end — all O(n) O(1).",
        "LRU Cache: doubly linked list (O(1) remove anywhere) + dict (O(1) lookup).",
    ]),

    next_lesson("04", "Stacks and Queues"),
])


# =============================================================================
# 04 — Stacks and Queues
# =============================================================================
build_notebook("04_Stacks_Queues.ipynb", [
    banner("04", "Stacks and Queues",
           "LIFO and FIFO — monotonic stacks, deques, and priority queues.",
           learn=[
               "Stack: LIFO — push, pop, peek, isEmpty",
               "Queue: FIFO — enqueue, dequeue, peek",
               "Monotonic stack — next greater/smaller element",
               "Deque (double-ended queue) patterns",
               "Priority Queue with heapq",
               "Min stack, stack-based expression evaluation",
           ],
           prereq=["Arrays and Strings"]),
    DIVIDER,

    section(1, "Stack implementation and use cases",
        "**LIFO** — Last In, First Out. Python list is a perfect stack."),
    *example('''# Stack using Python list
class Stack:
    def __init__(self): self._data = []
    def push(self, val): self._data.append(val)          # O(1)
    def pop(self):                                         # O(1)
        if not self._data: raise IndexError("stack empty")
        return self._data.pop()
    def peek(self): return self._data[-1] if self._data else None  # O(1)
    def is_empty(self): return len(self._data) == 0
    def __len__(self): return len(self._data)
    def __repr__(self): return f"Stack({self._data})"

# Classic: valid parentheses
def valid_parentheses(s):
    stack  = Stack()
    pairs  = {")": "(", "]": "[", "}": "{"}
    for c in s:
        if c in "([{":
            stack.push(c)
        elif c in ")]}":
            if stack.is_empty() or stack.peek() != pairs[c]:
                return False
            stack.pop()
    return stack.is_empty()

tests = ["()", "()[]{}", "(]", "([)]", "{[]}"]
for t in tests:
    print(f"  {t:10s} -> {valid_parentheses(t)}")
print()

# Evaluate RPN (Reverse Polish Notation)
def eval_rpn(tokens):
    stack = []
    ops = {
        "+": lambda a, b: a + b,
        "-": lambda a, b: a - b,
        "*": lambda a, b: a * b,
        "/": lambda a, b: int(a / b),
    }
    for t in tokens:
        if t in ops:
            b, a = stack.pop(), stack.pop()
            stack.append(ops[t](a, b))
        else:
            stack.append(int(t))
    return stack[0]

expressions = [
    (["2","1","+","3","*"], 9),
    (["4","13","5","/","+"], 6),
]
for tokens, expected in expressions:
    result = eval_rpn(tokens)
    print(f"  RPN {' '.join(tokens)} = {result}  (expected {expected})")'''),
    DIVIDER,

    section(2, "Monotonic stack",
        "Maintain a stack in monotonically increasing or decreasing order — O(n) for next greater/smaller."),
    *example('''# Next Greater Element — O(n) using monotonic decreasing stack
def next_greater(arr):
    n      = len(arr)
    result = [-1] * n
    stack  = []          # indices, decreasing values
    for i, val in enumerate(arr):
        while stack and arr[stack[-1]] < val:
            idx          = stack.pop()
            result[idx]  = val        # current val is NGE for idx
        stack.append(i)
    return result

arr = [2, 1, 2, 4, 3]
print(f"Array          : {arr}")
print(f"Next Greater   : {next_greater(arr)}")   # [4,2,4,-1,-1]
print()

# Next Smaller Element
def next_smaller(arr):
    n = len(arr); result = [-1] * n; stack = []
    for i, val in enumerate(arr):
        while stack and arr[stack[-1]] > val:
            result[stack.pop()] = val
        stack.append(i)
    return result

print(f"Next Smaller   : {next_smaller(arr)}")   # [-1,missing,...-1]
print()

# Largest rectangle in histogram — O(n)
def largest_rectangle(heights):
    stack = []   # monotonic increasing stack of indices
    max_area = 0
    heights = heights + [0]   # sentinel
    for i, h in enumerate(heights):
        start = i
        while stack and heights[stack[-1]] > h:
            idx      = stack.pop()
            width    = i - (stack[-1] + 1 if stack else 0)
            max_area = max(max_area, heights[idx] * width)
            start    = idx
        stack.append(start)
        if start != i: stack[-1] = i  # use actual index
    return max_area

# Simplified version
def largest_rect(heights):
    stack = [-1]; max_area = 0
    for i, h in enumerate(heights + [0]):
        while stack[-1] != -1 and heights[stack[-1]] >= h:
            height   = heights[stack.pop()]
            width    = i - stack[-1] - 1
            max_area = max(max_area, height * width)
        stack.append(i)
    return max_area

print(f"Largest rectangle in [2,1,5,6,2,3]: {largest_rect([2,1,5,6,2,3])}")  # 10'''),
    DIVIDER,

    section(3, "Queue with deque",
        "Use `collections.deque` for O(1) append and popleft."),
    *example('''from collections import deque

class Queue:
    def __init__(self): self._data = deque()
    def enqueue(self, val): self._data.append(val)       # O(1)
    def dequeue(self):                                    # O(1)
        if not self._data: raise IndexError("queue empty")
        return self._data.popleft()
    def peek(self): return self._data[0] if self._data else None
    def is_empty(self): return len(self._data) == 0
    def __len__(self): return len(self._data)
    def __repr__(self): return f"Queue({list(self._data)})"

# BFS using queue
def bfs_grid(grid, start, end):
    """Find shortest path in grid. 0=open, 1=wall."""
    rows, cols = len(grid), len(grid[0])
    q = deque([(start, 0)])
    visited = {start}
    directions = [(0,1),(0,-1),(1,0),(-1,0)]
    while q:
        (r, c), dist = q.popleft()
        if (r, c) == end: return dist
        for dr, dc in directions:
            nr, nc = r+dr, c+dc
            if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]==0 and (nr,nc) not in visited:
                visited.add((nr,nc)); q.append(((nr,nc), dist+1))
    return -1

grid = [
    [0, 0, 0, 0],
    [1, 1, 0, 1],
    [0, 0, 0, 0],
    [0, 1, 1, 0],
]
print(f"BFS shortest path (0,0) to (3,3): {bfs_grid(grid, (0,0), (3,3))}")
print()

# Sliding window maximum — O(n) using monotonic deque
def sliding_window_max(arr, k):
    result = []
    dq = deque()  # stores indices, decreasing values
    for i, val in enumerate(arr):
        while dq and arr[dq[-1]] < val:
            dq.pop()
        dq.append(i)
        if dq[0] == i - k:   # remove elements outside window
            dq.popleft()
        if i >= k - 1:
            result.append(arr[dq[0]])
    return result

arr = [1,3,-1,-3,5,3,6,7]
print(f"Sliding max (k=3): {sliding_window_max(arr, 3)}")  # [3,3,5,5,6,7]'''),
    DIVIDER,

    section(4, "Min stack and heap",
        "Stack that retrieves minimum in O(1), and heap-based priority queue."),
    *example('''import heapq

# Min Stack — O(1) push, pop, getMin
class MinStack:
    def __init__(self):
        self.stack    = []   # (value, current_min)
    def push(self, val):
        curr_min = min(val, self.stack[-1][1]) if self.stack else val
        self.stack.append((val, curr_min))
    def pop(self):
        return self.stack.pop()[0]
    def top(self):
        return self.stack[-1][0]
    def get_min(self):
        return self.stack[-1][1]

ms = MinStack()
for v in [5, 3, 7, 2, 6]: ms.push(v)
print("MinStack operations:")
print(f"  top={ms.top()} min={ms.get_min()}")
ms.pop()
print(f"  after pop: top={ms.top()} min={ms.get_min()}")
ms.pop()
print(f"  after pop: top={ms.top()} min={ms.get_min()}")
print()

# Python heapq — min heap
h = []
for v in [5, 3, 7, 1, 4]:
    heapq.heappush(h, v)
print("Min heap pops:", [heapq.heappop(h) for _ in range(5)])

# Max heap: negate values
max_h = []
for v in [5, 3, 7, 1, 4]:
    heapq.heappush(max_h, -v)
print("Max heap pops:", [-heapq.heappop(max_h) for _ in range(5)])

# K largest elements
def k_largest(arr, k):
    return heapq.nlargest(k, arr)

def k_smallest(arr, k):
    return heapq.nsmallest(k, arr)

arr = [3,1,4,1,5,9,2,6,5,3]
print(f"3 largest  of {arr}: {k_largest(arr, 3)}")
print(f"3 smallest of {arr}: {k_smallest(arr, 3)}")'''),

    tricks([
        "Monotonic stack: pop when current element violates monotonic property — O(n) amortised.",
        "Min stack: store `(value, current_min)` pairs — O(1) getMin without extra stack.",
        "Max heap in Python: `heapq.heappush(h, -x)` — negate on push and pop.",
        "deque as sliding window: pop from both ends — maintain max/min window in O(n).",
        "Stack for DFS, queue for BFS — fundamental pattern for graph traversal.",
    ]),

    facts([
        "Python's `heapq` implements a binary min-heap — `heappush`/`heappop` are O(log n).",
        "The 'two-stack queue' trick implements a queue with two stacks — amortised O(1) ops.",
        "Monotonic stack was popularised by competitive programmers — elegant O(n) for 'next greater'.",
        "The call stack in your CPU is literally a stack — function calls push, returns pop.",
    ]),

    pitfalls([
        "Using `list.pop(0)` for queue — it's O(n). Always use `collections.deque`.",
        "Forgetting `heapq` is a min-heap — negate for max-heap.",
        "Monotonic stack: think carefully whether to use strict (<) or non-strict (<=) comparison.",
        "Empty stack/queue: always check before peek/pop to avoid IndexError.",
    ]),

    *practice(
        warmup=[
            "Implement valid parentheses checker using a stack.",
            "Implement a queue using two stacks.",
            "Find the next greater element for each element in an array.",
        ],
        core=[
            "Implement MinStack with O(1) getMin.",
            "Sliding window maximum using a monotonic deque.",
            "Evaluate arithmetic expression with +,-,*,/ in RPN.",
            "Daily temperatures: for each day, find days until a warmer temperature.",
        ],
        challenge=[
            "Largest rectangle in histogram — O(n) monotonic stack.",
            "Implement a stack supporting push, pop, top, and retrieving the median in O(1).",
            "Design a circular queue with fixed capacity.",
        ],
    ),
    solutions("""from collections import deque
import heapq

# Queue with two stacks
class QueueTwoStacks:
    def __init__(self): self.inbox=[]; self.outbox=[]
    def enqueue(self,x): self.inbox.append(x)
    def dequeue(self):
        if not self.outbox:
            while self.inbox: self.outbox.append(self.inbox.pop())
        return self.outbox.pop()

q=QueueTwoStacks()
for x in [1,2,3]: q.enqueue(x)
print([q.dequeue() for _ in range(3)])  # [1,2,3]

# Daily temperatures
def daily_temps(T):
    res=[0]*len(T); stack=[]
    for i,t in enumerate(T):
        while stack and T[stack[-1]]<t:
            j=stack.pop(); res[j]=i-j
        stack.append(i)
    return res
print(daily_temps([73,74,75,71,69,72,76,73]))  # [1,1,4,2,1,1,0,0]

# Largest rectangle O(n)
def largest_rect(h):
    stack=[-1]; best=0
    for i,height in enumerate(h+[0]):
        while stack[-1]!=-1 and h[stack[-1]]>=height:
            height_=h[stack.pop()]
            width=i-stack[-1]-1
            best=max(best,height_*width)
        stack.append(i)
    return best
print(largest_rect([2,1,5,6,2,3]))  # 10

# Min Stack
class MinStack:
    def __init__(self): self.s=[]
    def push(self,v): self.s.append((v,min(v,self.s[-1][1]) if self.s else v))
    def pop(self): return self.s.pop()[0]
    def top(self): return self.s[-1][0]
    def get_min(self): return self.s[-1][1]

ms=MinStack()
for v in [3,5,2,1,4]: ms.push(v)
print(f'top={ms.top()} min={ms.get_min()}')
"""),

    quiz([
        ("Stack vs queue — key difference?", "Stack: LIFO — last in, first out (pop from same end as push). Queue: FIFO — first in, first out (dequeue from opposite end to enqueue)."),
        ("Monotonic stack — when to use?", "When you need the next/previous greater or smaller element for each position. Pop elements that violate the monotonic property — O(n) total."),
        ("Min stack — how to get O(1) getMin?", "Store pairs (value, current_min_so_far). Each push updates the running minimum. getMin just reads the top pair's second element."),
        ("heapq — min or max heap?", "Min heap. Negate values to simulate max heap: push -x, pop and negate result."),
    ]),

    recap([
        "Stack (LIFO): Python list — use for DFS, expression parsing, monotonic problems.",
        "Queue (FIFO): collections.deque — use for BFS, sliding window, scheduling.",
        "Monotonic stack: O(n) next greater/smaller — pop when current breaks monotonic property.",
        "heapq: Python min-heap — negate for max. k-largest/smallest in O(n log k).",
    ]),

    next_lesson("05", "Hash Tables"),
])


# =============================================================================
# 05 — Hash Tables
# =============================================================================
build_notebook("05_Hash_Tables.ipynb", [
    banner("05", "Hash Tables",
           "O(1) average insert, delete, lookup — the most powerful data structure in practice.",
           learn=[
               "Hash function and collision resolution",
               "Python dict and set — internal workings",
               "Frequency counting, grouping, deduplication",
               "Two-sum and variations with hash maps",
               "Design HashMap from scratch",
               "Counter, defaultdict, OrderedDict patterns",
           ],
           prereq=["Arrays and Strings"]),
    DIVIDER,

    section(1, "How hash tables work",
        "A hash table maps keys to values using a **hash function** to compute the storage index.  \n\n"
        "1. **Hash**: key → integer index via hash function\n"
        "2. **Compress**: index % array_size → bucket index\n"
        "3. **Store**: place (key, value) in that bucket\n"
        "4. **Collision handling**: chaining (linked list) or open addressing (probing)"),
    *example('''# Build a simple hash map from scratch
class HashMap:
    """Open-addressing with linear probing. Educational purposes."""
    def __init__(self, capacity=16):
        self.capacity = capacity
        self.size     = 0
        self.buckets  = [None] * capacity   # (key, value) or DELETED
        self.DELETED  = object()

    def _hash(self, key):
        return hash(key) % self.capacity

    def _probe(self, key):
        idx = self._hash(key)
        while self.buckets[idx] is not None:
            if self.buckets[idx] is not self.DELETED and self.buckets[idx][0] == key:
                return idx
            idx = (idx + 1) % self.capacity
        return idx

    def put(self, key, value):
        if self.size / self.capacity > 0.7:
            self._resize()
        idx = self._probe(key)
        if self.buckets[idx] is None or self.buckets[idx] is self.DELETED:
            self.size += 1
        self.buckets[idx] = (key, value)

    def get(self, key):
        idx = self._probe(key)
        if self.buckets[idx] and self.buckets[idx] is not self.DELETED:
            return self.buckets[idx][1]
        return None

    def remove(self, key):
        idx = self._probe(key)
        if self.buckets[idx] and self.buckets[idx] is not self.DELETED:
            self.buckets[idx] = self.DELETED; self.size -= 1

    def _resize(self):
        old = self.buckets
        self.capacity *= 2; self.buckets = [None]*self.capacity; self.size=0
        for b in old:
            if b and b is not self.DELETED:
                self.put(b[0], b[1])

hm = HashMap()
hm.put("apple", 5); hm.put("banana", 3); hm.put("cherry", 8)
print(f"apple  -> {hm.get('apple')}")
print(f"banana -> {hm.get('banana')}")
hm.remove("banana")
print(f"banana -> {hm.get('banana')} (removed)")
print(f"Load factor: {hm.size}/{hm.capacity} = {hm.size/hm.capacity:.2f}")'''),
    DIVIDER,

    section(2, "Hash map patterns",
        "Most hash map problems fall into a small number of patterns."),
    *example('''from collections import Counter, defaultdict

# Pattern 1: Frequency counting
def top_k_frequent(nums, k):
    count  = Counter(nums)
    return [x for x, _ in count.most_common(k)]

print("Top 3 frequent:", top_k_frequent([1,1,1,2,2,3,4,4,4,4], 3))
print()

# Pattern 2: Grouping / bucketing
def group_anagrams(strs):
    groups = defaultdict(list)
    for s in strs:
        groups[tuple(sorted(s))].append(s)
    return list(groups.values())

print("Anagram groups:", group_anagrams(["eat","tea","tan","ate","nat","bat"]))
print()

# Pattern 3: Two-pass (count then check)
def first_unique_char(s):
    count = Counter(s)
    for i, c in enumerate(s):
        if count[c] == 1: return i
    return -1

print(f"First unique in 'leetcode': index {first_unique_char('leetcode')}")
print(f"First unique in 'aabb'    : index {first_unique_char('aabb')}")
print()

# Pattern 4: Prefix sum + hash map (seen before)
def subarray_sum_k(nums, k):
    seen = {0: 1}; curr = 0; count = 0
    for x in nums:
        curr += x
        count += seen.get(curr - k, 0)
        seen[curr] = seen.get(curr, 0) + 1
    return count

print(f"Subarrays summing to 3 in [1,2,1,2,1]: {subarray_sum_k([1,2,1,2,1], 3)}")
print()

# Pattern 5: Hash map for O(1) lookup
def two_sum(nums, target):
    seen = {}
    for i, x in enumerate(nums):
        if target - x in seen: return [seen[target-x], i]
        seen[x] = i

print(f"Two sum [2,7,11,15] target=9: {two_sum([2,7,11,15], 9)}")'''),
    DIVIDER,

    section(3, "Counter and defaultdict",
        "Python's power tools built on dict."),
    *example('''from collections import Counter, defaultdict, OrderedDict

# Counter
c = Counter("hello world")
print("Counter:", c)
print("Most common 3:", c.most_common(3))
print("Subtract:", Counter("hello") - Counter("world"))
print()

# defaultdict — never KeyError
word_positions = defaultdict(list)
text = "the cat sat on the mat the cat"
for i, word in enumerate(text.split()):
    word_positions[word].append(i)
print("Word positions:", dict(word_positions))
print()

# Graph with defaultdict
graph = defaultdict(set)
edges = [(1,2),(1,3),(2,4),(3,4),(4,5)]
for u, v in edges:
    graph[u].add(v); graph[v].add(u)
print("Adjacency list:", dict(graph))
print()

# OrderedDict — remembers insertion order (Python 3.7+ dict also does this)
# Use case: LRU cache, frequency order
od = OrderedDict()
for key in ["c", "a", "b"]:
    od[key] = ord(key)
od.move_to_end("c")   # move to end (most recently used)
print("OrderedDict:", list(od.items()))
od.move_to_end("a", last=False)  # move to front (least recently used)
print("After move_to_end:", list(od.items()))
print()

# setdefault vs defaultdict
d = {}
for word in "to be or not to be".split():
    d.setdefault(word, 0)
    d[word] += 1
print("Word counts:", d)'''),
    DIVIDER,

    section(4, "Advanced hash patterns",
        "More sophisticated applications of hash maps."),
    *example('''from collections import Counter

# Longest consecutive sequence — O(n) with set
def longest_consecutive(nums):
    num_set = set(nums)
    best = 0
    for n in num_set:
        if n - 1 not in num_set:   # start of sequence
            length = 1
            while n + length in num_set:
                length += 1
            best = max(best, length)
    return best

print(f"Longest consecutive [100,4,200,1,3,2]: {longest_consecutive([100,4,200,1,3,2])}")  # 4
print()

# Four-sum count — O(n^2) with hash map
def four_sum_count(A, B, C, D):
    ab_sums = Counter(a + b for a in A for b in B)
    count = 0
    for c in C:
        for d in D:
            count += ab_sums.get(-(c + d), 0)
    return count

print(f"4-sum count: {four_sum_count([1,2],[-2,-1],[-1,2],[0,2])}")  # 2
print()

# Check if array is subset
def is_subset(small, big):
    return Counter(small) <= Counter(big)

print(f"[1,2] subset of [1,2,3]: {is_subset([1,2], [1,2,3])}")
print(f"[1,4] subset of [1,2,3]: {is_subset([1,4], [1,2,3])}")
print()

# Isomorphic strings
def is_isomorphic(s, t):
    s_to_t, t_to_s = {}, {}
    for cs, ct in zip(s, t):
        if cs in s_to_t and s_to_t[cs] != ct: return False
        if ct in t_to_s and t_to_s[ct] != cs: return False
        s_to_t[cs] = ct; t_to_s[ct] = cs
    return True

for s, t in [("egg","add"),("foo","bar"),("paper","title")]:
    print(f"  isomorphic({s!r},{t!r}) = {is_isomorphic(s,t)}")'''),

    tricks([
        "Counter arithmetic: `Counter(a) - Counter(b)` removes keys with count <= 0.",
        "defaultdict(list) for grouping, defaultdict(int) for counting, defaultdict(set) for graph.",
        "`dict.get(key, default)` avoids KeyError — use instead of `if key in dict: ... else ...`.",
        "Frozenset or sorted tuple as dict key for unordered group keys (anagrams, pairs).",
        "`Counter.most_common(k)` — O(n + k log k) to get k most frequent elements.",
    ]),

    facts([
        "Python dict has been open-addressed since Python 3.6 and insertion-ordered since 3.7.",
        "Python's hash table load factor threshold is 2/3 — auto-resizes to keep performance.",
        "Hashing floats can be tricky — `hash(1.0) == hash(1) == 1` in Python.",
        "Python `frozenset` and `tuple` are hashable — can be used as dict keys.",
    ]),

    pitfalls([
        "Mutable objects (list, dict) can't be dict keys — use tuple or frozenset instead.",
        "Hash collision worst case is O(n) — don't assume O(1) in adversarial inputs.",
        "Counter('-'.join(a)) != Counter(a) for multi-character strings — always use list/Counter.",
        "Not accounting for hash randomisation in Python 3.3+ — `hash(s)` differs between runs.",
    ]),

    *practice(
        warmup=[
            "Count word frequency in a sentence using Counter.",
            "Find all duplicates in an array using a set.",
            "Find the first non-repeating character in a string.",
        ],
        core=[
            "Group words that are anagrams together — O(n*k) where k = average word length.",
            "Find longest consecutive sequence in unsorted array — O(n).",
            "Check if two strings are isomorphic.",
            "Minimum window substring using sliding window + hash map.",
        ],
        challenge=[
            "Design a HashMap from scratch with open addressing and load factor resizing.",
            "Find all four elements in 4 arrays that sum to zero — O(n^2) with hash map.",
            "Implement a time-based key-value store: set(key, value, timestamp), get(key, timestamp).",
        ],
    ),
    solutions("""from collections import Counter, defaultdict
import bisect

# Duplicates in array
def find_duplicates(nums):
    seen=set(); dups=[]
    for n in nums:
        if n in seen: dups.append(n)
        else: seen.add(n)
    return dups
print(find_duplicates([1,2,3,1,2,5,6,5]))

# Longest consecutive
def longest_consecutive(nums):
    s=set(nums); best=0
    for n in s:
        if n-1 not in s:
            l=0
            while n+l in s: l+=1
            best=max(best,l)
    return best
print(longest_consecutive([100,4,200,1,3,2]))  # 4

# Time-based KV store
class TimeMap:
    def __init__(self): self.store=defaultdict(list)
    def set(self,k,v,t): self.store[k].append((t,v))
    def get(self,k,t):
        if k not in self.store: return ''
        arr=self.store[k]
        i=bisect.bisect_right(arr,(t,chr(127)))-1
        return arr[i][1] if i>=0 else ''

tm=TimeMap()
tm.set('foo','bar',1); tm.set('foo','bar2',4)
print(tm.get('foo',4))  # bar2
print(tm.get('foo',3))  # bar
print(tm.get('foo',0))  # ''
"""),

    quiz([
        ("Average time complexity of dict lookup?", "O(1) average — hash computed, bucket found in O(1). Worst case O(n) with many collisions, but very rare with Python's hash."),
        ("Why can't you use a list as a dict key?", "Lists are mutable — their hash would change if modified. Python requires hashable (immutable) keys."),
        ("Counter vs defaultdict(int)?", "Counter has extra features: most_common(), arithmetic operations (+,-,&,|), element(). defaultdict(int) is simpler and faster for basic counting."),
        ("How to count pairs with sum k efficiently?", "Hash map: for each x, check if k-x is in the map. O(n) time, O(n) space."),
    ]),

    recap([
        "Hash table: O(1) average insert/delete/lookup — foundation of Python dict and set.",
        "Patterns: frequency count (Counter), grouping (defaultdict), two-pass, prefix+hash.",
        "Keys must be hashable — use tuple/frozenset for compound keys.",
        "Counter: most_common(), subtraction, union — powerful frequency analysis tool.",
    ]),

    next_lesson("06", "Trees"),
])


# =============================================================================
# 06 — Trees
# =============================================================================
build_notebook("06_Trees.ipynb", [
    banner("06", "Trees",
           "Binary trees — traversals, recursion patterns, and tree properties.",
           learn=[
               "Tree terminology: root, leaf, height, depth, subtree",
               "Binary tree node implementation",
               "Tree traversals: inorder, preorder, postorder, level-order",
               "Recursive tree patterns",
               "Common tree problems: height, diameter, path sum",
               "Serialise and deserialise a binary tree",
           ],
           prereq=["Linked Lists", "Stacks and Queues", "Recursion basics"]),
    DIVIDER,

    section(1, "Tree fundamentals",
        "| Term | Definition |\n"
        "|------|------------|\n"
        "| Root | Topmost node — no parent |\n"
        "| Leaf | Node with no children |\n"
        "| Height | Longest path from root to leaf |\n"
        "| Depth | Distance from root to a node |\n"
        "| Balanced | Height difference between subtrees <= 1 |\n"
        "| Complete | All levels filled except possibly last |\n"
        "| Perfect | All leaves at same level, all internal nodes have 2 children |"),
    *example('''from collections import deque

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val   = val
        self.left  = left
        self.right = right

def make_tree(values):
    """Build tree from level-order list (None = missing node)."""
    if not values or values[0] is None: return None
    root = TreeNode(values[0])
    q = deque([root]); i = 1
    while q and i < len(values):
        node = q.popleft()
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i]); q.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i]); q.append(node.right)
        i += 1
    return root

def tree_height(root):
    if not root: return 0
    return 1 + max(tree_height(root.left), tree_height(root.right))

def count_nodes(root):
    if not root: return 0
    return 1 + count_nodes(root.left) + count_nodes(root.right)

def count_leaves(root):
    if not root: return 0
    if not root.left and not root.right: return 1
    return count_leaves(root.left) + count_leaves(root.right)

#       1
#      / \\
#     2   3
#    / \\ / \\
#   4  5 6  7
tree = make_tree([1, 2, 3, 4, 5, 6, 7])
print(f"Height  : {tree_height(tree)}")    # 3
print(f"Nodes   : {count_nodes(tree)}")    # 7
print(f"Leaves  : {count_leaves(tree)}")   # 4'''),
    DIVIDER,

    section(2, "Tree traversals",
        "Four fundamental ways to visit every node:"),
    *example('''from collections import deque

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val=val; self.left=left; self.right=right

def make_tree(values):
    if not values or values[0] is None: return None
    root=TreeNode(values[0]); q=deque([root]); i=1
    while q and i<len(values):
        node=q.popleft()
        if i<len(values) and values[i] is not None:
            node.left=TreeNode(values[i]); q.append(node.left)
        i+=1
        if i<len(values) and values[i] is not None:
            node.right=TreeNode(values[i]); q.append(node.right)
        i+=1
    return root

root = make_tree([1,2,3,4,5,6,7])

# 1. Inorder (L -> root -> R) — gives sorted order for BST
def inorder(node):
    if not node: return []
    return inorder(node.left) + [node.val] + inorder(node.right)

# 2. Preorder (root -> L -> R) — used for tree serialisation
def preorder(node):
    if not node: return []
    return [node.val] + preorder(node.left) + preorder(node.right)

# 3. Postorder (L -> R -> root) — used for tree deletion, expression eval
def postorder(node):
    if not node: return []
    return postorder(node.left) + postorder(node.right) + [node.val]

# 4. Level-order (BFS) — used for level-by-level processing
def level_order(root):
    if not root: return []
    result = []; q = deque([root])
    while q:
        level = []
        for _ in range(len(q)):
            node = q.popleft()
            level.append(node.val)
            if node.left:  q.append(node.left)
            if node.right: q.append(node.right)
        result.append(level)
    return result

print(f"Inorder   : {inorder(root)}")     # [4,2,5,1,6,3,7]
print(f"Preorder  : {preorder(root)}")    # [1,2,4,5,3,6,7]
print(f"Postorder : {postorder(root)}")   # [4,5,2,6,7,3,1]
print(f"Level-order: {level_order(root)}")# [[1],[2,3],[4,5,6,7]]

# Iterative inorder — O(n) time, O(h) space
def inorder_iterative(root):
    result = []; stack = []; curr = root
    while curr or stack:
        while curr: stack.append(curr); curr = curr.left
        curr = stack.pop(); result.append(curr.val); curr = curr.right
    return result

print(f"Inorder (iterative): {inorder_iterative(root)}")'''),
    DIVIDER,

    section(3, "Recursive tree patterns",
        "Most tree problems follow one of these recursive templates."),
    *example('''class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val=val; self.left=left; self.right=right

from collections import deque

def make_tree(values):
    if not values or values[0] is None: return None
    root=TreeNode(values[0]); q=deque([root]); i=1
    while q and i<len(values):
        node=q.popleft()
        if i<len(values) and values[i] is not None:
            node.left=TreeNode(values[i]); q.append(node.left)
        i+=1
        if i<len(values) and values[i] is not None:
            node.right=TreeNode(values[i]); q.append(node.right)
        i+=1
    return root

# Pattern 1: Return value up from children
def max_depth(root):
    if not root: return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))

# Pattern 2: Pass value down to children
def path_sum_exists(root, target):
    if not root: return False
    if not root.left and not root.right: return root.val == target
    remaining = target - root.val
    return path_sum_exists(root.left, remaining) or path_sum_exists(root.right, remaining)

# Pattern 3: Use nonlocal / class state for global tracking
def diameter(root):
    best = [0]
    def dfs(node):
        if not node: return 0
        left  = dfs(node.left)
        right = dfs(node.right)
        best[0] = max(best[0], left + right)   # diameter through this node
        return 1 + max(left, right)             # height returned up
    dfs(root)
    return best[0]

# Pattern 4: Mirror / symmetry check
def is_symmetric(root):
    def check(l, r):
        if not l and not r: return True
        if not l or not r:  return False
        return l.val == r.val and check(l.left, r.right) and check(l.right, r.left)
    return check(root.left, root.right) if root else True

tree1 = make_tree([1,2,3,4,5,6,7])
tree2 = make_tree([1,2,2,3,4,4,3])   # symmetric

print(f"Max depth    : {max_depth(tree1)}")           # 3
print(f"Path sum 7   : {path_sum_exists(tree1, 7)}")  # True (1->3->3... no, 1+2+4=7 yes)
print(f"Diameter     : {diameter(tree1)}")            # 6 (4-2-1-3-7)
print(f"Symmetric t2 : {is_symmetric(tree2)}")        # True'''),
    DIVIDER,

    section(4, "Serialise and deserialise",
        "Convert tree to string and back — commonly asked in interviews."),
    *example('''from collections import deque

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val=val; self.left=left; self.right=right

def serialize(root):
    """Preorder with null markers. O(n)."""
    result = []
    def dfs(node):
        if not node: result.append("null"); return
        result.append(str(node.val))
        dfs(node.left); dfs(node.right)
    dfs(root)
    return ",".join(result)

def deserialize(data):
    """Rebuild from preorder string. O(n)."""
    vals = iter(data.split(","))
    def dfs():
        val = next(vals)
        if val == "null": return None
        node = TreeNode(int(val))
        node.left  = dfs()
        node.right = dfs()
        return node
    return dfs()

# Build tree manually
root = TreeNode(1)
root.left = TreeNode(2); root.right = TreeNode(3)
root.left.left = TreeNode(4); root.right.left = TreeNode(5)

serialised = serialize(root)
print(f"Serialised: {serialised}")

restored = deserialize(serialised)
print(f"Root of restored tree: {restored.val}")
print(f"Root.left.val: {restored.left.val}")
print(f"Serialised again (verify): {serialize(restored)}")

# Level-order serialisation (LeetCode style)
def serialize_level(root):
    if not root: return "[]"
    q = deque([root]); result = []
    while q:
        node = q.popleft()
        if node:
            result.append(str(node.val))
            q.append(node.left); q.append(node.right)
        else:
            result.append("null")
    # Strip trailing nulls
    while result and result[-1] == "null":
        result.pop()
    return "[" + ",".join(result) + "]"

print(f"Level-order serialised: {serialize_level(root)}")'''),

    tricks([
        "Recursive template: base case (empty node), process, recurse left and right.",
        "Pass a mutable container (list) as nonlocal state instead of using `nonlocal`.",
        "Height = 1 + max(height(left), height(right)) — foundation of many tree calculations.",
        "Level-order BFS: process queue level by level using `for _ in range(len(q))`.",
        "Inorder of BST = sorted array — verify BST by checking inorder is non-decreasing.",
    ]),

    facts([
        "A complete binary tree with n nodes has height O(log n).",
        "A linked list is a degenerate tree (each node has only right child) — height O(n).",
        "Python's recursion limit is 1000 — for deep trees, use iterative traversal.",
        "Morris traversal visits all nodes inorder with O(1) extra space by temporarily modifying tree.",
    ]),

    pitfalls([
        "Forgetting base case `if not node: return 0/None/True` — causes AttributeError.",
        "Confusing depth (distance from root) with height (distance to furthest leaf).",
        "Using global variable for tree problem state — use `nonlocal` or pass a list.",
        "Level-order: forgetting to check `if node.left` before appending — None in queue causes crash.",
    ]),

    *practice(
        warmup=[
            "Write inorder, preorder, postorder traversals recursively.",
            "Find the height of a binary tree.",
            "Count the number of nodes in a binary tree.",
        ],
        core=[
            "Check if a binary tree is balanced (height of subtrees differ by at most 1).",
            "Find all root-to-leaf paths that sum to a target.",
            "Find the lowest common ancestor (LCA) of two nodes.",
            "Check if two trees are identical.",
        ],
        challenge=[
            "Serialise and deserialise a binary tree.",
            "Find the maximum path sum in a binary tree (path can go through any node).",
            "Construct a binary tree from preorder and inorder traversal arrays.",
        ],
    ),
    solutions("""from collections import deque

class TreeNode:
    def __init__(self,v=0,l=None,r=None): self.val=v; self.left=l; self.right=r

def make_tree(vals):
    if not vals: return None
    root=TreeNode(vals[0]); q=deque([root]); i=1
    while q and i<len(vals):
        n=q.popleft()
        if i<len(vals) and vals[i] is not None: n.left=TreeNode(vals[i]); q.append(n.left)
        i+=1
        if i<len(vals) and vals[i] is not None: n.right=TreeNode(vals[i]); q.append(n.right)
        i+=1
    return root

# Balanced check
def is_balanced(root):
    def height(n):
        if not n: return 0
        l,r=height(n.left),height(n.right)
        if l==-1 or r==-1 or abs(l-r)>1: return -1
        return 1+max(l,r)
    return height(root)!=-1

print(is_balanced(make_tree([3,9,20,None,None,15,7])))  # True
print(is_balanced(make_tree([1,2,2,3,3,None,None,4,4])))  # False

# LCA
def lca(root,p,q):
    if not root or root.val in (p,q): return root
    l=lca(root.left,p,q); r=lca(root.right,p,q)
    return root if l and r else l or r

t=make_tree([3,5,1,6,2,0,8,None,None,7,4])
print(lca(t,5,1).val)  # 3
print(lca(t,5,4).val)  # 5

# Max path sum
def max_path_sum(root):
    best=[float('-inf')]
    def dfs(n):
        if not n: return 0
        l=max(dfs(n.left),0); r=max(dfs(n.right),0)
        best[0]=max(best[0],n.val+l+r)
        return n.val+max(l,r)
    dfs(root)
    return best[0]

print(max_path_sum(make_tree([-10,9,20,None,None,15,7])))  # 42
"""),

    quiz([
        ("Inorder traversal of a BST?", "Produces nodes in sorted (ascending) order — left < root < right property guarantees this."),
        ("Recursion base case for trees?", "`if not node: return 0/None/False` — handle the empty tree case first."),
        ("How to find LCA in binary tree (not BST)?", "DFS: if both left and right subtrees return non-None, current node is LCA. Otherwise propagate the non-None result upward."),
        ("Time/space of tree traversal?", "O(n) time (visit every node), O(h) space for recursion stack where h = height. O(log n) for balanced, O(n) for skewed."),
    ]),

    recap([
        "Four traversals: inorder (L-root-R), preorder (root-L-R), postorder (L-R-root), level-order (BFS).",
        "Recursive template: base case → process → recurse children → return.",
        "Height/depth: O(n) recursive — 1 + max(height(left), height(right)).",
        "Diameter: use a list [best] to track global max across recursive calls.",
    ]),

    next_lesson("07", "Binary Search Trees"),
])


# =============================================================================
# 07 — Binary Search Trees
# =============================================================================
build_notebook("07_Binary_Search_Trees.ipynb", [
    banner("07", "Binary Search Trees",
           "Ordered data structure — O(log n) search, insert, delete in balanced trees.",
           learn=[
               "BST property and invariant",
               "Search, insert, delete operations",
               "BST validation",
               "Inorder successor and predecessor",
               "Balanced BSTs: AVL tree concepts",
               "Python sortedcontainers.SortedList as BST alternative",
           ],
           prereq=["Trees"]),
    DIVIDER,

    section(1, "BST property and operations",
        "BST invariant: **left.val < node.val < right.val** for all nodes.  \n\n"
        "This gives O(log n) search for balanced trees — O(n) worst case (skewed)."),
    *example('''class BST:
    class Node:
        def __init__(self, val):
            self.val = val; self.left = self.right = None

    def __init__(self): self.root = None

    def insert(self, val):
        def _insert(node, val):
            if not node: return self.Node(val)
            if val < node.val: node.left  = _insert(node.left,  val)
            elif val > node.val: node.right = _insert(node.right, val)
            return node
        self.root = _insert(self.root, val)

    def search(self, val):
        node = self.root
        while node:
            if val == node.val: return True
            node = node.left if val < node.val else node.right
        return False

    def delete(self, val):
        def _delete(node, val):
            if not node: return None
            if val < node.val:
                node.left = _delete(node.left, val)
            elif val > node.val:
                node.right = _delete(node.right, val)
            else:
                if not node.left: return node.right
                if not node.right: return node.left
                # Find inorder successor (min of right subtree)
                succ = node.right
                while succ.left: succ = succ.left
                node.val = succ.val
                node.right = _delete(node.right, succ.val)
            return node
        self.root = _delete(self.root, val)

    def inorder(self):
        result = []
        def dfs(node):
            if node: dfs(node.left); result.append(node.val); dfs(node.right)
        dfs(self.root)
        return result

bst = BST()
for v in [5, 3, 7, 1, 4, 6, 8]: bst.insert(v)
print(f"Inorder (sorted): {bst.inorder()}")
print(f"Search 4: {bst.search(4)}")
print(f"Search 9: {bst.search(9)}")
bst.delete(3)
print(f"After deleting 3: {bst.inorder()}")'''),
    DIVIDER,

    section(2, "BST validation",
        "Check if a tree satisfies the BST property — pass valid range down the tree."),
    *example('''class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val=val; self.left=left; self.right=right

def is_valid_bst(root):
    """Pass min/max bounds down. O(n) time, O(h) space."""
    def validate(node, lo, hi):
        if not node: return True
        if node.val <= lo or node.val >= hi: return False
        return (validate(node.left,  lo, node.val) and
                validate(node.right, node.val, hi))
    return validate(root, float("-inf"), float("inf"))

# Also: inorder must be strictly increasing
def is_valid_bst_inorder(root):
    prev = [float("-inf")]
    def inorder(node):
        if not node: return True
        if not inorder(node.left): return False
        if node.val <= prev[0]: return False
        prev[0] = node.val
        return inorder(node.right)
    return inorder(root)

def make_node(v,l=None,r=None): return TreeNode(v,l,r)

# Valid BST
t1 = make_node(5, make_node(3, make_node(1), make_node(4)),
                  make_node(7, make_node(6), make_node(8)))

# Invalid: 6 is in right subtree of 5 but left subtree of 7 — but node is 4
#     5
#    / \\
#   1   4    <- 4 < 5, invalid
#  / \\
# 3   6
t2 = make_node(5, make_node(1, make_node(3), make_node(6)), make_node(4))

for i, (tree, name) in enumerate([(t1,"Valid BST"), (t2,"Invalid BST")]):
    r1 = is_valid_bst(tree)
    r2 = is_valid_bst_inorder(tree)
    print(f"{name}: bounds={r1}, inorder={r2}")'''),
    DIVIDER,

    section(3, "Inorder successor and kth smallest",
        "Key BST operations for range queries."),
    *example('''class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val=val; self.left=left; self.right=right

def kth_smallest(root, k):
    """O(h + k) with iterative inorder."""
    stack = []; curr = root
    count = 0
    while curr or stack:
        while curr: stack.append(curr); curr = curr.left
        curr = stack.pop(); count += 1
        if count == k: return curr.val
        curr = curr.right
    return -1

def kth_largest(root, k):
    """Reverse inorder (R -> root -> L)."""
    stack = []; curr = root; count = 0
    while curr or stack:
        while curr: stack.append(curr); curr = curr.right
        curr = stack.pop(); count += 1
        if count == k: return curr.val
        curr = curr.left
    return -1

def inorder_successor(root, p_val):
    """Node with smallest value > p_val."""
    successor = None; node = root
    while node:
        if p_val < node.val:
            successor = node; node = node.left
        else:
            node = node.right
    return successor

# Build BST: 5,3,7,1,4,6,8
def build_bst(vals):
    def insert(r, v):
        if not r: return TreeNode(v)
        if v < r.val: r.left=insert(r.left,v)
        else: r.right=insert(r.right,v)
        return r
    root = None
    for v in vals: root = insert(root, v)
    return root

bst = build_bst([5, 3, 7, 1, 4, 6, 8])
print(f"1st smallest: {kth_smallest(bst, 1)}")  # 1
print(f"3rd smallest: {kth_smallest(bst, 3)}")  # 4
print(f"1st largest : {kth_largest(bst, 1)}")   # 8
print(f"Successor of 4: {inorder_successor(bst, 4).val}")  # 5
print(f"Successor of 7: {inorder_successor(bst, 7).val}")  # 8'''),
    DIVIDER,

    section(4, "Python sortedcontainers",
        "`SortedList` gives O(log n) insert/delete/search with list-like access — a BST-like tool."),
    *example('''try:
    from sortedcontainers import SortedList

    sl = SortedList()
    for v in [5, 3, 7, 1, 4, 6, 8]:
        sl.add(v)
    print(f"SortedList: {list(sl)}")
    sl.remove(3)
    print(f"After remove(3): {list(sl)}")
    # O(log n) operations
    print(f"5 in sl: {5 in sl}")
    print(f"Index of 6: {sl.index(6)}")
    print(f"Bisect left 5: {sl.bisect_left(5)}")
    # k-th element
    print(f"2nd element (0-indexed): {sl[1]}")
    # Count elements in range
    lo, hi = 4, 7
    print(f"Elements in [{lo}, {hi}): {sl[sl.bisect_left(lo):sl.bisect_left(hi)]}")

except ImportError:
    print("pip install sortedcontainers")
    print()
    print("SortedList provides O(log n) sorted operations:")
    print("  sl.add(x)           — O(log n) insert maintaining sorted order")
    print("  sl.remove(x)        — O(log n) remove")
    print("  sl.bisect_left(x)   — O(log n) binary search")
    print("  sl[i]               — O(log n) kth element")
    print("  sl[a:b]             — O(b-a) sorted slice")'''),

    tricks([
        "BST delete: find inorder successor (min of right subtree) and replace the deleted node's value.",
        "Validate BST: pass `(lo, hi)` bounds down — don't just compare parent and child.",
        "kth smallest iterative inorder is O(h+k) — stops early, better than full traversal.",
        "`sortedcontainers.SortedList` is a pure-Python sorted structure — O(log n) all ops.",
        "BST range query [a,b]: inorder traversal stopping early when node.val > b.",
    ]),

    facts([
        "An AVL tree maintains height O(log n) via rotations after every insert/delete.",
        "Python's standard library has no built-in BST — use `sortedcontainers` or implement one.",
        "Red-Black trees are used in Linux kernel scheduler, Java TreeMap, and C++ std::map.",
        "A perfectly balanced BST with n nodes has height floor(log2(n)).",
    ]),

    pitfalls([
        "Validating BST only by checking parent-child — must check full range (pass lo/hi bounds).",
        "Forgetting that duplicate handling matters — strict BST: left < root < right, no duplicates.",
        "BST deletion is the hardest operation — remember 3 cases: leaf, one child, two children.",
        "Unbalanced BST degrades to O(n) — always use balanced variant for production code.",
    ]),

    *practice(
        warmup=[
            "Insert values [5,3,7,1,4,6,8] into a BST — print inorder.",
            "Search for values 4 and 9 in the BST.",
            "Find the minimum and maximum values in the BST.",
        ],
        core=[
            "Validate whether a given binary tree is a valid BST.",
            "Find the kth smallest element in a BST.",
            "Find the lowest common ancestor in a BST (use BST property).",
            "Convert a sorted array to a height-balanced BST.",
        ],
        challenge=[
            "Implement BST delete with all three cases.",
            "Find the kth largest element in a BST without extra space.",
            "Implement a floor/ceiling function: largest value <= x, smallest >= x.",
        ],
    ),
    solutions("""class TreeNode:
    def __init__(self,v=0,l=None,r=None): self.val=v; self.left=l; self.right=r

def build_bst(vals):
    def ins(r,v):
        if not r: return TreeNode(v)
        if v<r.val: r.left=ins(r.left,v)
        else: r.right=ins(r.right,v)
        return r
    r=None
    for v in vals: r=ins(r,v)
    return r

# Sorted array to balanced BST
def sorted_to_bst(nums):
    if not nums: return None
    mid=len(nums)//2
    return TreeNode(nums[mid],sorted_to_bst(nums[:mid]),sorted_to_bst(nums[mid+1:]))

bst=sorted_to_bst([1,2,3,4,5,6,7])
def inorder(n):
    if not n: return []
    return inorder(n.left)+[n.val]+inorder(n.right)
print('Balanced BST inorder:', inorder(bst))

# LCA in BST (uses property)
def lca_bst(root,p,q):
    while root:
        if p<root.val and q<root.val: root=root.left
        elif p>root.val and q>root.val: root=root.right
        else: return root.val
bst2=build_bst([6,2,8,0,4,7,9,None,None,3,5])
print('LCA(2,8):', lca_bst(bst2,2,8))  # 6
print('LCA(2,4):', lca_bst(bst2,2,4))  # 2

# Floor and ceiling
def floor(root,x):
    res=None
    while root:
        if root.val==x: return x
        elif root.val<x: res=root.val; root=root.right
        else: root=root.left
    return res

def ceiling(root,x):
    res=None
    while root:
        if root.val==x: return x
        elif root.val>x: res=root.val; root=root.left
        else: root=root.right
    return res

bst3=build_bst([5,3,7,1,4,6,8])
print(f'floor(3.5)={floor(bst3,3)} ceil(3.5)={ceiling(bst3,4)}')
"""),

    quiz([
        ("Why validate BST with min/max bounds?", "Parent-child comparison alone misses violations deeper in the tree. E.g., a node in the right subtree of root=5 can't have value 4 even if its parent is 7."),
        ("BST delete — two-children case?", "Find inorder successor (minimum of right subtree), copy its value to the deleted node, then delete the successor (which has at most one child)."),
        ("Time complexity of BST operations?", "O(log n) average for balanced, O(n) worst case (skewed/degenerate tree). Use AVL/Red-Black for O(log n) guaranteed."),
        ("Why is inorder of BST sorted?", "BST property: left < root < right. Inorder visits left before root before right — so values come in ascending order."),
    ]),

    recap([
        "BST property: left < node < right — enables O(log n) search in balanced trees.",
        "Validate with min/max bounds passed down — not just parent-child comparison.",
        "Delete: leaf (remove), one child (splice out), two children (replace with inorder successor).",
        "Use `sortedcontainers.SortedList` in Python for sorted dynamic sets with O(log n) ops.",
    ]),

    next_lesson("08", "Heaps and Priority Queues"),
])

print(f"\nDSA Part 1 (lessons 00-07) built in {ROOT.resolve()}")
