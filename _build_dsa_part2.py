"""DSA notebooks Part 2 — lessons 08-14 (heaps, graphs, graph algos, sorting, searching, recursion, DP)."""
from _dsa_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 08 — Heaps and Priority Queues
# =============================================================================
build_notebook("08_Heaps_Priority_Queues.ipynb", [
    banner("08", "Heaps and Priority Queues",
           "The binary heap — O(log n) insert and extract, O(1) peek at min/max.",
           learn=[
               "Binary heap property and array representation",
               "heapify, push, pop — O(log n) operations",
               "Python heapq module — min-heap and max-heap tricks",
               "K-way merge, top-K, running median",
               "Priority queue applications: Dijkstra, scheduling",
           ],
           prereq=["Trees", "Arrays"]),
    DIVIDER,

    section(1, "Binary heap fundamentals",
        "A binary heap is a **complete binary tree** stored in an array.  \n\n"
        "**Min-heap property**: every parent <= its children.  \n\n"
        "Array representation: node at index i has:  \n"
        "- Left child at `2*i + 1`\n"
        "- Right child at `2*i + 2`\n"
        "- Parent at `(i - 1) // 2`"),
    *example('''class MinHeap:
    def __init__(self): self._data = []

    def push(self, val):
        self._data.append(val)
        self._sift_up(len(self._data) - 1)

    def pop(self):
        if len(self._data) == 1: return self._data.pop()
        min_val = self._data[0]
        self._data[0] = self._data.pop()   # move last to root
        self._sift_down(0)
        return min_val

    def peek(self): return self._data[0] if self._data else None

    def _sift_up(self, i):
        parent = (i - 1) // 2
        while i > 0 and self._data[i] < self._data[parent]:
            self._data[i], self._data[parent] = self._data[parent], self._data[i]
            i = parent; parent = (i - 1) // 2

    def _sift_down(self, i):
        n = len(self._data)
        while True:
            smallest = i
            l, r = 2*i+1, 2*i+2
            if l < n and self._data[l] < self._data[smallest]: smallest = l
            if r < n and self._data[r] < self._data[smallest]: smallest = r
            if smallest == i: break
            self._data[i], self._data[smallest] = self._data[smallest], self._data[i]
            i = smallest

    def __len__(self): return len(self._data)
    def __repr__(self): return f"MinHeap({self._data})"

h = MinHeap()
for v in [5, 3, 7, 1, 4, 6, 8]: h.push(v)
print(f"Heap after inserts: {h}")
print(f"Peek (min): {h.peek()}")
print(f"Pops in order: {[h.pop() for _ in range(len(h))]}")
print()

# Build heap from array in O(n) — heapify
import heapq
arr = [5, 3, 7, 1, 4, 6, 8]
heapq.heapify(arr)      # O(n) — in-place
print(f"heapify result: {arr}")
print(f"heappop x3: {[heapq.heappop(arr) for _ in range(3)]}")'''),
    DIVIDER,

    section(2, "heapq patterns",
        "Python's `heapq` — min-heap only. Use negation for max-heap."),
    *example('''import heapq

# Top-K largest elements — O(n log k)
def top_k_largest(nums, k):
    # Min-heap of size k — evict smallest when heap exceeds k
    heap = []
    for n in nums:
        heapq.heappush(heap, n)
        if len(heap) > k:
            heapq.heappop(heap)
    return sorted(heap, reverse=True)

print(f"Top 3 of [3,1,4,1,5,9,2,6]: {top_k_largest([3,1,4,1,5,9,2,6], 3)}")
# Alternatively:
print(f"heapq.nlargest(3,...): {heapq.nlargest(3, [3,1,4,1,5,9,2,6])}")
print()

# K-th largest
def kth_largest(nums, k):
    heap = nums[:k]
    heapq.heapify(heap)
    for n in nums[k:]:
        if n > heap[0]:
            heapq.heapreplace(heap, n)
    return heap[0]

print(f"4th largest [3,2,1,5,6,4]: {kth_largest([3,2,1,5,6,4], 2)}")  # 5
print()

# Merge k sorted lists — O(n log k)
def merge_k_sorted(lists):
    heap = []
    for i, lst in enumerate(lists):
        if lst: heapq.heappush(heap, (lst[0], i, 0))
    result = []
    while heap:
        val, i, j = heapq.heappop(heap)
        result.append(val)
        if j + 1 < len(lists[i]):
            heapq.heappush(heap, (lists[i][j+1], i, j+1))
    return result

lists = [[1,4,7],[2,5,8],[3,6,9]]
print(f"Merge {lists} -> {merge_k_sorted(lists)}")
print()

# Custom objects in heap: use tuple (priority, item)
tasks = [(3,"low"), (1,"high"), (2,"medium")]
heapq.heapify(tasks)
print(f"Task scheduling: {[heapq.heappop(tasks)[1] for _ in range(3)]}")'''),
    DIVIDER,

    section(3, "Running median",
        "Maintain median as stream arrives — two heaps: max-heap for lower half, min-heap for upper half."),
    *example('''import heapq

class MedianFinder:
    def __init__(self):
        self.lo = []   # max-heap (lower half) — store negated
        self.hi = []   # min-heap (upper half)

    def add_num(self, num):
        # Always add to lo first
        heapq.heappush(self.lo, -num)
        # Balance: lo top must be <= hi top
        if self.hi and -self.lo[0] > self.hi[0]:
            heapq.heappush(self.hi, -heapq.heappop(self.lo))
        # Size balance: lo can have at most 1 more element
        if len(self.lo) > len(self.hi) + 1:
            heapq.heappush(self.hi, -heapq.heappop(self.lo))
        elif len(self.hi) > len(self.lo):
            heapq.heappush(self.lo, -heapq.heappop(self.hi))

    def find_median(self):
        if len(self.lo) > len(self.hi):
            return float(-self.lo[0])
        return (-self.lo[0] + self.hi[0]) / 2

mf = MedianFinder()
stream = [1, 2, 3, 4, 5, 6]
for n in stream:
    mf.add_num(n)
    print(f"  Add {n}: median = {mf.find_median()}")'''),

    tricks([
        "Heap in Python is min-heap — negate values for max-heap: push -x, pop and negate.",
        "`heapq.heapreplace(h, val)` = pop then push in one O(log n) operation.",
        "`heapq.heapify(arr)` builds heap in O(n) — better than n x O(log n) pushes.",
        "Two-heap median: lo = max-heap (lower half), hi = min-heap (upper half). Keep sizes balanced.",
        "Lazy deletion: push (priority, item) — when popped, skip if item already processed.",
    ]),

    facts([
        "Building a heap from n elements takes O(n) — not O(n log n) as naively expected.",
        "Heap sort is O(n log n) in-place but not used in practice — poor cache performance.",
        "Dijkstra's shortest path uses a priority queue (heap) — O((V+E) log V).",
        "Python heapq module was added in Python 2.3 and is based on Floyd's heap-building algorithm.",
    ]),

    pitfalls([
        "Python heapq is a min-heap — forgot to negate for max-heap is a very common bug.",
        "Comparing tuples in heapq: if first elements are equal, Python compares second — ensure secondary key is comparable.",
        "Not using heapreplace when you want to pop+push atomically — two separate calls can disrupt heap property temporarily.",
    ]),

    *practice(
        warmup=[
            "Push [5,3,7,1,4] into a heapq and pop all elements — verify sorted order.",
            "Find the 3rd largest element in an array using a min-heap of size 3.",
        ],
        core=[
            "Merge 3 sorted arrays into one sorted array using a heap — O(n log k).",
            "Find top-K frequent elements in an array.",
            "Implement the running median stream algorithm.",
            "Task scheduler: given tasks and cooldown n, find minimum time to finish all tasks.",
        ],
        challenge=[
            "Find the kth smallest element in a sorted matrix — O(k log n) with heap.",
            "Median of a sliding window of size k across an array.",
            "Implement a min-heap from scratch with push, pop, heapify.",
        ],
    ),
    solutions("""import heapq
from collections import Counter

# Top-K frequent
def top_k_freq(nums, k):
    c=Counter(nums)
    return [x for x,_ in heapq.nsmallest(k,c.items(),key=lambda p:-p[1])]

print(top_k_freq([1,1,1,2,2,3],2))  # [1,2]

# Running median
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

mf=MedianFinder()
for n in [1,2,3,4,5]: mf.add(n); print(f'add {n}: median={mf.median()}')

# Kth smallest in sorted matrix
def kth_smallest_matrix(matrix, k):
    n=len(matrix)
    heap=[(matrix[0][0],0,0)]
    visited={(0,0)}
    for _ in range(k-1):
        val,r,c=heapq.heappop(heap)
        if r+1<n and (r+1,c) not in visited:
            heapq.heappush(heap,(matrix[r+1][c],r+1,c)); visited.add((r+1,c))
        if c+1<n and (r,c+1) not in visited:
            heapq.heappush(heap,(matrix[r][c+1],r,c+1)); visited.add((r,c+1))
    return heapq.heappop(heap)[0]

mat=[[1,5,9],[10,11,13],[12,13,15]]
print(f'8th smallest in matrix: {kth_smallest_matrix(mat,8)}')  # 13
"""),

    quiz([
        ("Why is heapify O(n) and not O(n log n)?", "Most nodes are near the leaves and need fewer swaps. The mathematical sum works out to O(n). About n/2 nodes need 0 sifting, n/4 need 1, etc."),
        ("Two-heap median — why two heaps?", "lo (max-heap) stores lower half, hi (min-heap) stores upper half. Median is top of lo (odd total) or average of both tops (even total). All ops O(log n)."),
        ("heapreplace vs heappop + heappush?", "heapreplace is one O(log n) operation. heappop + heappush is two O(log n) operations. heapreplace is also more efficient when the new item is small."),
        ("Top-K with a heap vs sorting?", "Heap O(n log k), sorting O(n log n). For k << n, heap is much faster. heapq.nlargest(k, arr) uses this internally."),
    ]),

    recap([
        "Min-heap: parent <= children — O(log n) push/pop, O(1) peek, O(n) build.",
        "heapq: Python min-heap — negate for max-heap, tuple (priority, item) for custom ordering.",
        "Top-K: min-heap of size k — O(n log k) beats sorting for small k.",
        "Running median: lo (max-heap lower) + hi (min-heap upper) — maintain balanced sizes.",
    ]),

    next_lesson("09", "Graphs"),
])


# =============================================================================
# 09 — Graphs
# =============================================================================
build_notebook("09_Graphs.ipynb", [
    banner("09", "Graphs",
           "Represent and traverse any network — BFS, DFS, connected components.",
           learn=[
               "Graph representations: adjacency list, matrix, edge list",
               "BFS — shortest path, level-order traversal",
               "DFS — cycle detection, topological sort",
               "Connected components",
               "Bipartite check",
               "Union-Find (Disjoint Set Union)",
           ],
           prereq=["Stacks and Queues", "Hash Tables"]),
    DIVIDER,

    section(1, "Graph representations",
        "| Representation | Space | Edge check | Neighbours |\n"
        "|----------------|-------|------------|------------|\n"
        "| Adjacency list | O(V+E) | O(degree) | O(degree) |\n"
        "| Adjacency matrix | O(V^2) | O(1) | O(V) |\n"
        "| Edge list | O(E) | O(E) | O(E) |\n\n"
        "Adjacency list is almost always best for sparse graphs."),
    *example('''from collections import defaultdict

class Graph:
    def __init__(self, directed=False):
        self.adj = defaultdict(list)
        self.directed = directed

    def add_edge(self, u, v, weight=1):
        self.adj[u].append((v, weight))
        if not self.directed:
            self.adj[v].append((u, weight))

    def neighbours(self, u): return self.adj[u]
    def vertices(self): return list(self.adj.keys())

# Build undirected and directed graphs
g_undirected = Graph(directed=False)
edges = [(1,2),(1,3),(2,4),(3,4),(4,5)]
for u,v in edges: g_undirected.add_edge(u,v)
print("Undirected adjacency list:")
for v in sorted(g_undirected.vertices()):
    print(f"  {v}: {sorted(nb for nb,_ in g_undirected.adj[v])}")

print()
g_directed = Graph(directed=True)
for u,v in edges: g_directed.add_edge(u,v)
print("Directed adjacency list:")
for v in sorted(g_directed.vertices()):
    print(f"  {v} -> {sorted(nb for nb,_ in g_directed.adj[v])}")

# Adjacency matrix
n = 6
matrix = [[0]*n for _ in range(n)]
for u,v in edges:
    matrix[u][v] = 1; matrix[v][u] = 1
print()
print("Adjacency matrix (1-5):")
for row in matrix[1:6]: print(" ", row[1:6])'''),
    DIVIDER,

    section(2, "BFS — Breadth-First Search",
        "Explores level by level — finds shortest path in unweighted graphs."),
    *example('''from collections import defaultdict, deque

def bfs(graph, start):
    """Returns BFS traversal order and distances from start."""
    visited  = {start: 0}
    queue    = deque([start])
    order    = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbour, _ in graph.adj.get(node, []):
            if neighbour not in visited:
                visited[neighbour] = visited[node] + 1
                queue.append(neighbour)
    return order, visited

def shortest_path_bfs(graph, start, end):
    """BFS shortest path — works for unweighted graphs."""
    parent  = {start: None}
    queue   = deque([start])
    while queue:
        node = queue.popleft()
        if node == end:
            # Reconstruct path
            path = []; curr = end
            while curr is not None:
                path.append(curr); curr = parent[curr]
            return path[::-1]
        for nb, _ in graph.adj.get(node, []):
            if nb not in parent:
                parent[nb] = node; queue.append(nb)
    return []  # no path

from collections import defaultdict
class Graph:
    def __init__(self): self.adj = defaultdict(list)
    def add_edge(self,u,v): self.adj[u].append((v,1)); self.adj[v].append((u,1))

g = Graph()
for u,v in [(1,2),(1,3),(2,4),(3,4),(4,5),(3,6)]: g.add_edge(u,v)
order, dist = bfs(g, 1)
print(f"BFS order: {order}")
print(f"Distances from 1: {dist}")
print(f"Shortest path 1->5: {shortest_path_bfs(g, 1, 5)}")
print(f"Shortest path 1->6: {shortest_path_bfs(g, 1, 6)}")'''),
    DIVIDER,

    section(3, "DFS — Depth-First Search",
        "Explores as deep as possible before backtracking — cycle detection, topological sort."),
    *example('''from collections import defaultdict

class Graph:
    def __init__(self, n): self.adj = defaultdict(list); self.n = n
    def add_edge(self,u,v): self.adj[u].append(v); self.adj[v].append(u)

def dfs_recursive(graph, start, visited=None):
    if visited is None: visited = set()
    visited.add(start)
    for nb in graph.adj[start]:
        if nb not in visited:
            dfs_recursive(graph, nb, visited)
    return visited

def dfs_iterative(graph, start):
    visited = set(); stack = [start]; order = []
    while stack:
        node = stack.pop()
        if node in visited: continue
        visited.add(node); order.append(node)
        for nb in graph.adj[node]:
            if nb not in visited: stack.append(nb)
    return order

# Cycle detection in undirected graph
def has_cycle_undirected(graph, n):
    visited = set()
    def dfs(node, parent):
        visited.add(node)
        for nb in graph.adj[node]:
            if nb not in visited:
                if dfs(nb, node): return True
            elif nb != parent: return True
        return False
    for node in range(n):
        if node not in visited and dfs(node, -1): return True
    return False

# Cycle detection in directed graph (using DFS + recursion stack)
def has_cycle_directed(adj, n):
    WHITE, GRAY, BLACK = 0, 1, 2
    color = [WHITE] * n
    def dfs(node):
        color[node] = GRAY
        for nb in adj[node]:
            if color[nb] == GRAY: return True
            if color[nb] == WHITE and dfs(nb): return True
        color[node] = BLACK
        return False
    return any(dfs(i) for i in range(n) if color[i] == WHITE)

g = Graph(6)
for u,v in [(0,1),(0,2),(1,3),(2,3),(3,4),(4,5)]: g.add_edge(u,v)
print(f"DFS recursive from 0: {sorted(dfs_recursive(g, 0))}")
print(f"Has cycle (undirected): {has_cycle_undirected(g, 6)}")  # False

# Add a cycle
g2 = Graph(4)
for u,v in [(0,1),(1,2),(2,0)]: g2.add_edge(u,v)
print(f"Has cycle (cycle graph): {has_cycle_undirected(g2, 4)}")  # True'''),
    DIVIDER,

    section(4, "Union-Find (Disjoint Set Union)",
        "O(α(n)) ≈ O(1) amortised for union and find — best for connectivity queries."),
    *example('''class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank   = [0] * n
        self.components = n

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])  # path compression
        return self.parent[x]

    def union(self, x, y):
        rx, ry = self.find(x), self.find(y)
        if rx == ry: return False   # already connected
        # Union by rank
        if self.rank[rx] < self.rank[ry]: rx, ry = ry, rx
        self.parent[ry] = rx
        if self.rank[rx] == self.rank[ry]: self.rank[rx] += 1
        self.components -= 1
        return True

    def connected(self, x, y): return self.find(x) == self.find(y)
    def count(self): return self.components

# Count connected components
uf = UnionFind(6)   # nodes 0-5
edges = [(0,1),(0,2),(3,4)]
for u,v in edges: uf.union(u,v)
print(f"Components after {edges}: {uf.count()}")  # 3

# Detect cycle with Union-Find
def has_cycle_uf(n, edges):
    uf = UnionFind(n)
    for u, v in edges:
        if not uf.union(u, v):   # already connected = cycle
            return True
    return False

print(f"Has cycle [0-1,1-2,2-0]: {has_cycle_uf(3, [(0,1),(1,2),(2,0)])}")  # True
print(f"Has cycle [0-1,1-2,0-3]: {has_cycle_uf(4, [(0,1),(1,2),(0,3)])}")   # False

# Minimum spanning tree — Kruskal's uses Union-Find
def kruskal(n, edges):
    uf = UnionFind(n)
    mst_cost = 0; mst_edges = []
    for cost, u, v in sorted(edges):
        if uf.union(u, v):
            mst_cost += cost; mst_edges.append((u,v,cost))
    return mst_cost, mst_edges

weighted_edges = [(1,0,1),(2,0,2),(3,1,3),(4,2,3),(5,1,4),(6,3,4)]
cost, mst = kruskal(5, weighted_edges)
print(f"Kruskal MST cost: {cost}, edges: {mst}")'''),
    DIVIDER,

    section(5, "Topological sort",
        "Linear ordering of vertices such that for every directed edge u→v, u comes before v."),
    *example('''from collections import defaultdict, deque

# Kahn's algorithm (BFS-based) — O(V+E)
def topological_sort_kahn(n, edges):
    adj     = defaultdict(list)
    in_deg  = [0] * n
    for u, v in edges:
        adj[u].append(v); in_deg[v] += 1
    queue = deque(i for i in range(n) if in_deg[i] == 0)
    order = []
    while queue:
        node = queue.popleft(); order.append(node)
        for nb in adj[node]:
            in_deg[nb] -= 1
            if in_deg[nb] == 0: queue.append(nb)
    return order if len(order) == n else []  # empty = cycle detected

# DFS-based topological sort
def topological_sort_dfs(n, edges):
    adj     = defaultdict(list)
    for u, v in edges: adj[u].append(v)
    visited = set(); stack = []
    def dfs(node):
        visited.add(node)
        for nb in adj[node]:
            if nb not in visited: dfs(nb)
        stack.append(node)
    for node in range(n):
        if node not in visited: dfs(node)
    return stack[::-1]

edges = [(5,2),(5,0),(4,0),(4,1),(2,3),(3,1)]
n = 6
print(f"Kahn's topo sort: {topological_sort_kahn(n, edges)}")
print(f"DFS topo sort   : {topological_sort_dfs(n, edges)}")

# Course schedule (cycle detection in directed graph)
def can_finish(num_courses, prerequisites):
    order = topological_sort_kahn(num_courses, prerequisites)
    return len(order) == num_courses

print(f"Can finish [2, [[1,0]]]: {can_finish(2, [[1,0]])}")    # True
print(f"Can finish [2, [[1,0],[0,1]]]: {can_finish(2, [[1,0],[0,1]])}")  # False (cycle)'''),

    tricks([
        "BFS for shortest path in unweighted graph; Dijkstra for weighted (non-negative).",
        "DFS + recursion stack (GRAY color) detects cycles in directed graphs.",
        "Union-Find with path compression + union by rank: O(α(n)) ≈ O(1) per operation.",
        "Topological sort only exists for DAGs (directed acyclic graphs).",
        "Kahn's algorithm: if result length < n, cycle exists — use for course schedule.",
    ]),

    facts([
        "Euler proved the Königsberg bridges problem in 1736 — first graph theory result.",
        "The internet's routing protocols (BGP, OSPF) are graph algorithms in production.",
        "Facebook's social graph has 3 billion nodes and 400 billion edges.",
        "Union-Find with both optimisations achieves amortised O(α(n)) — practically O(1).",
    ]),

    pitfalls([
        "BFS visited set: add to visited when enqueuing, not when dequeuing — prevents duplicates.",
        "DFS on graphs (not trees): always track visited nodes — trees can't have cycles.",
        "Topological sort only works on DAGs — check for cycles first or use Kahn's (detects automatically).",
        "UnionFind parent array indices must match node labels — use a dict for non-integer nodes.",
    ]),

    *practice(
        warmup=[
            "Build an undirected graph from edge list and print adjacency list.",
            "BFS from node 0 — print traversal order and distances.",
            "DFS from node 0 — print traversal order iteratively.",
        ],
        core=[
            "Count connected components in an undirected graph.",
            "Detect cycle in a directed graph.",
            "Topological sort a DAG — use both Kahn's and DFS approaches.",
            "Check if a graph is bipartite (2-colourable) using BFS.",
        ],
        challenge=[
            "Find all strongly connected components using Kosaraju's algorithm.",
            "Clone a graph (deep copy with new nodes).",
            "Word ladder: find minimum steps from word A to word B changing one letter at a time.",
        ],
    ),
    solutions("""from collections import defaultdict, deque

# Connected components
def count_components(n, edges):
    adj=defaultdict(list)
    for u,v in edges: adj[u].append(v); adj[v].append(u)
    visited=set(); count=0
    def dfs(node):
        visited.add(node)
        for nb in adj[node]:
            if nb not in visited: dfs(nb)
    for i in range(n):
        if i not in visited: dfs(i); count+=1
    return count

print(count_components(5,[(0,1),(1,2),(3,4)]))  # 2

# Bipartite check
def is_bipartite(n, edges):
    adj=defaultdict(list)
    for u,v in edges: adj[u].append(v); adj[v].append(u)
    color={}
    for start in range(n):
        if start in color: continue
        q=deque([start]); color[start]=0
        while q:
            node=q.popleft()
            for nb in adj[node]:
                if nb not in color: color[nb]=1-color[node]; q.append(nb)
                elif color[nb]==color[node]: return False
    return True

print(is_bipartite(4,[(0,1),(1,2),(2,3),(3,0)]))   # True (even cycle)
print(is_bipartite(3,[(0,1),(1,2),(2,0)]))          # False (odd cycle)

# Word ladder
def word_ladder(begin, end, word_list):
    word_set=set(word_list)
    if end not in word_set: return 0
    q=deque([(begin,1)]); visited={begin}
    while q:
        word,steps=q.popleft()
        for i in range(len(word)):
            for c in 'abcdefghijklmnopqrstuvwxyz':
                nw=word[:i]+c+word[i+1:]
                if nw==end: return steps+1
                if nw in word_set and nw not in visited:
                    visited.add(nw); q.append((nw,steps+1))
    return 0

print(word_ladder('hit','cog',['hot','dot','dog','lot','log','cog']))  # 5
"""),

    quiz([
        ("BFS vs DFS — when to use which?", "BFS: shortest path in unweighted graph, level-order processing. DFS: cycle detection, topological sort, connected components, exploring all paths."),
        ("Union-Find find() with path compression?", "On each find(), make every node on the path point directly to the root. Amortises future finds to O(1). Combined with union by rank: O(α(n)) per op."),
        ("Topological sort — when impossible?", "When the directed graph has a cycle — a node depends on itself (directly or indirectly). Kahn's algorithm detects this: result length < n."),
        ("Bipartite graph definition?", "Can be 2-coloured such that no two adjacent nodes share the same colour. Equivalent to: contains no odd-length cycle."),
    ]),

    recap([
        "Graph representations: adjacency list (sparse) or matrix (dense). List is almost always better.",
        "BFS: shortest path unweighted — deque, visited set, enqueue neighbours when first seen.",
        "DFS: cycle detection, topological sort — track GRAY (in progress) and BLACK (done) nodes.",
        "Union-Find: O(α(n)) connectivity — with path compression and union by rank.",
    ]),

    next_lesson("10", "Graph Algorithms"),
])


# =============================================================================
# 10 — Graph Algorithms
# =============================================================================
build_notebook("10_Graph_Algorithms.ipynb", [
    banner("10", "Graph Algorithms",
           "Dijkstra, Bellman-Ford, Floyd-Warshall, Prim's, Kruskal's — classic graph algorithms.",
           learn=[
               "Dijkstra's shortest path — O((V+E) log V)",
               "Bellman-Ford — handles negative weights",
               "Floyd-Warshall — all-pairs shortest path",
               "Prim's and Kruskal's MST algorithms",
               "Bridges and articulation points",
           ],
           prereq=["Graphs"]),
    DIVIDER,

    section(1, "Dijkstra's algorithm",
        "Shortest path from source to all nodes — only works with non-negative weights."),
    *example('''import heapq
from collections import defaultdict

def dijkstra(graph, start, n):
    dist = [float('inf')] * n
    dist[start] = 0
    heap = [(0, start)]   # (cost, node)
    while heap:
        cost, node = heapq.heappop(heap)
        if cost > dist[node]: continue   # stale entry
        for nb, weight in graph[node]:
            new_dist = dist[node] + weight
            if new_dist < dist[nb]:
                dist[nb] = new_dist
                heapq.heappush(heap, (new_dist, nb))
    return dist

def dijkstra_path(graph, start, end, n):
    dist   = [float('inf')] * n; dist[start] = 0
    parent = [-1] * n
    heap   = [(0, start)]
    while heap:
        cost, node = heapq.heappop(heap)
        if cost > dist[node]: continue
        if node == end:
            path = []; curr = end
            while curr != -1: path.append(curr); curr = parent[curr]
            return dist[end], path[::-1]
        for nb, weight in graph[node]:
            nd = dist[node] + weight
            if nd < dist[nb]:
                dist[nb] = nd; parent[nb] = node
                heapq.heappush(heap, (nd, nb))
    return float('inf'), []

# Build weighted graph
g = defaultdict(list)
edges = [(0,1,4),(0,2,1),(2,1,2),(1,3,1),(2,3,5),(3,4,3)]
for u,v,w in edges: g[u].append((v,w)); g[v].append((u,w))

dist = dijkstra(g, 0, 5)
print(f"Shortest distances from 0: {dist}")
cost, path = dijkstra_path(g, 0, 4, 5)
print(f"Shortest path 0->4: {path} (cost={cost})")'''),
    DIVIDER,

    section(2, "Bellman-Ford",
        "Handles negative weights — O(V*E). Detects negative cycles."),
    *example('''def bellman_ford(n, edges, start):
    """
    edges: list of (u, v, weight)
    Returns distances or None if negative cycle.
    """
    dist = [float('inf')] * n
    dist[start] = 0
    # Relax all edges V-1 times
    for _ in range(n - 1):
        for u, v, w in edges:
            if dist[u] != float('inf') and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    # Detect negative cycles (Vth relaxation still improves)
    for u, v, w in edges:
        if dist[u] != float('inf') and dist[u] + w < dist[v]:
            return None  # negative cycle
    return dist

edges = [(0,1,4),(0,2,5),(1,2,-3),(1,3,6),(2,4,1),(3,4,2)]
result = bellman_ford(5, edges, 0)
print(f"Bellman-Ford from 0: {result}")

# Negative cycle example
neg_edges = [(0,1,1),(1,2,1),(2,1,-5)]  # cycle with negative total weight
result2 = bellman_ford(3, neg_edges, 0)
print(f"With negative cycle: {result2}")  # None'''),
    DIVIDER,

    section(3, "Floyd-Warshall",
        "All-pairs shortest path — O(V^3). Simple DP on distance matrix."),
    *example('''def floyd_warshall(n, edges):
    """Returns n x n distance matrix."""
    INF = float('inf')
    dist = [[INF]*n for _ in range(n)]
    for i in range(n): dist[i][i] = 0
    for u, v, w in edges:
        dist[u][v] = min(dist[u][v], w)

    for k in range(n):          # intermediate node
        for i in range(n):
            for j in range(n):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
    return dist

edges = [(0,1,3),(0,3,7),(1,0,8),(1,2,2),(2,0,5),(2,3,1),(3,0,2)]
dist = floyd_warshall(4, edges)
print("Floyd-Warshall all-pairs shortest paths:")
print(f"{'':4s}", end="")
for j in range(4): print(f"{j:8d}", end="")
print()
for i, row in enumerate(dist):
    print(f"  {i}: ", end="")
    for d in row: print(f"{'INF' if d==float('inf') else d:8}", end="")
    print()'''),
    DIVIDER,

    section(4, "Minimum Spanning Tree",
        "Tree connecting all vertices with minimum total edge weight."),
    *example('''import heapq
from collections import defaultdict

# Prim's algorithm — O(E log V) with heap
def prims(n, edges):
    adj = defaultdict(list)
    for u, v, w in edges: adj[u].append((w,v)); adj[v].append((w,u))

    visited  = set([0])
    heap     = adj[0][:]    # (weight, neighbour)
    heapq.heapify(heap)
    mst_cost = 0; mst_edges = []

    while heap and len(visited) < n:
        cost, node = heapq.heappop(heap)
        if node in visited: continue
        visited.add(node)
        mst_cost += cost; mst_edges.append((node, cost))
        for edge in adj[node]:
            if edge[1] not in visited:
                heapq.heappush(heap, edge)
    return mst_cost, mst_edges

# Kruskal's algorithm — O(E log E) with Union-Find
class UF:
    def __init__(self,n): self.p=list(range(n)); self.r=[0]*n
    def find(self,x):
        if self.p[x]!=x: self.p[x]=self.find(self.p[x])
        return self.p[x]
    def union(self,x,y):
        rx,ry=self.find(x),self.find(y)
        if rx==ry: return False
        if self.r[rx]<self.r[ry]: rx,ry=ry,rx
        self.p[ry]=rx
        if self.r[rx]==self.r[ry]: self.r[rx]+=1
        return True

def kruskals(n, edges):
    uf = UF(n); mst_cost = 0; mst_edges = []
    for w,u,v in sorted((w,u,v) for u,v,w in edges):
        if uf.union(u,v):
            mst_cost += w; mst_edges.append((u,v,w))
    return mst_cost, mst_edges

edges = [(0,1,4),(0,2,3),(1,2,1),(1,3,2),(2,3,4),(3,4,2),(2,4,5)]
n = 5
pc, pe = prims(n, edges)
kc, ke = kruskals(n, edges)
print(f"Prim's    MST cost: {pc}")
print(f"Kruskal's MST cost: {kc}")
print(f"Kruskal edges: {ke}")'''),

    tricks([
        "Dijkstra: skip stale heap entries with `if cost > dist[node]: continue`.",
        "Use Bellman-Ford when negative edges exist; use Floyd-Warshall for all-pairs.",
        "Kruskal's: sort edges by weight, union-find for cycle detection — easy to implement.",
        "Prim's: works like Dijkstra but for spanning tree — use for dense graphs.",
        "Negative cycle detection: if Bellman-Ford Vth iteration still improves, cycle exists.",
    ]),

    facts([
        "Dijkstra's was published by Edsger Dijkstra in 1959 — solved in 20 minutes over coffee.",
        "Floyd-Warshall is named after Robert Floyd and Stephen Warshall — published in 1962.",
        "A minimum spanning tree of n nodes has exactly n-1 edges.",
        "Google Maps uses A* (Dijkstra + heuristic) for routing — millions of queries per second.",
    ]),

    pitfalls([
        "Dijkstra fails with negative edges — use Bellman-Ford instead.",
        "Floyd-Warshall is O(V^3) — impractical for large graphs (V > 1000).",
        "MST is unique if all edge weights are distinct — otherwise multiple valid MSTs exist.",
        "Prim's starting node doesn't matter for total MST cost.",
    ]),

    *practice(
        warmup=[
            "Implement Dijkstra from node 0 — print distances to all other nodes.",
            "Build a weighted graph and find the MST using Kruskal's algorithm.",
        ],
        core=[
            "Find shortest path from A to B in a weighted graph using Dijkstra.",
            "Detect if a directed graph has a negative cycle using Bellman-Ford.",
            "Find all-pairs shortest path using Floyd-Warshall on a 4-node graph.",
            "Find minimum cost to connect all cities (MST) — Prim's or Kruskal's.",
        ],
        challenge=[
            "Network delay time: given travel times and source node, find max time to reach all nodes.",
            "Cheapest flight with at most K stops — modified Dijkstra/Bellman-Ford.",
            "Find all bridges (edges whose removal disconnects the graph) using DFS.",
        ],
    ),
    solutions("""import heapq
from collections import defaultdict

# Network delay time (Dijkstra)
def network_delay(times, n, k):
    g=defaultdict(list)
    for u,v,w in times: g[u].append((v,w))
    dist=[float('inf')]*(n+1); dist[k]=0
    heap=[(0,k)]
    while heap:
        cost,node=heapq.heappop(heap)
        if cost>dist[node]: continue
        for nb,w in g[node]:
            nd=dist[node]+w
            if nd<dist[nb]: dist[nb]=nd; heapq.heappush(heap,(nd,nb))
    ans=max(dist[1:])
    return ans if ans<float('inf') else -1

print(network_delay([(2,1,1),(2,3,1),(3,4,1)],4,2))  # 2

# Cheapest flight with at most k stops (Bellman-Ford variant)
def cheapest_flight(n, flights, src, dst, k):
    dist=[float('inf')]*(n); dist[src]=0
    for _ in range(k+1):
        temp=dist[:]
        for u,v,w in flights:
            if dist[u]+w<temp[v]: temp[v]=dist[u]+w
        dist=temp
    return dist[dst] if dist[dst]<float('inf') else -1

print(cheapest_flight(3,[(0,1,100),(1,2,100),(0,2,500)],0,2,1))  # 200

# All-pairs shortest path
def floyd(n, edges):
    INF=float('inf')
    d=[[INF]*n for _ in range(n)]
    for i in range(n): d[i][i]=0
    for u,v,w in edges: d[u][v]=min(d[u][v],w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k]+d[k][j]<d[i][j]: d[i][j]=d[i][k]+d[k][j]
    return d

d=floyd(4,[(0,1,3),(1,2,1),(2,3,2),(0,3,10)])
for row in d: print([x if x<1e9 else 'INF' for x in row])
"""),

    quiz([
        ("Dijkstra vs Bellman-Ford?", "Dijkstra: O((V+E)logV), no negative edges. Bellman-Ford: O(VE), handles negative edges, detects negative cycles."),
        ("When to use Floyd-Warshall?", "Small dense graphs needing all-pairs shortest paths. O(V^3) — use for V <= 500 or so. Dijkstra from each vertex is O(VE log V) which can be better for sparse."),
        ("Kruskal's vs Prim's for MST?", "Kruskal's: sort edges, union-find — better for sparse graphs. Prim's: priority queue, grow from one node — better for dense graphs."),
        ("How to detect negative cycle?", "Run Bellman-Ford. If the Vth relaxation (after V-1 relaxations) still improves any distance, a negative cycle exists."),
    ]),

    recap([
        "Dijkstra: O((V+E)logV) shortest path — non-negative weights, priority queue.",
        "Bellman-Ford: O(VE) — handles negatives, detects negative cycles.",
        "Floyd-Warshall: O(V^3) all-pairs — simple DP, small graphs only.",
        "MST: Kruskal's (sort + UF) or Prim's (greedy + heap) — both O(E log E).",
    ]),

    next_lesson("11", "Sorting Algorithms"),
])


# =============================================================================
# 11 — Sorting Algorithms
# =============================================================================
build_notebook("11_Sorting_Algorithms.ipynb", [
    banner("11", "Sorting Algorithms",
           "From bubble sort to radix sort — understand every classic sorting algorithm.",
           learn=[
               "Comparison sorts: bubble, insertion, selection, merge, quick, heap",
               "Non-comparison sorts: counting sort, radix sort, bucket sort",
               "Timsort — Python's built-in algorithm",
               "Stability, in-place, and adaptive properties",
               "Sorting in practice: key functions, custom comparators",
           ],
           prereq=["Arrays", "Heaps"]),
    DIVIDER,

    section(1, "Sorting algorithm comparison",
        "| Algorithm | Best | Average | Worst | Space | Stable |\n"
        "|-----------|------|---------|-------|-------|--------|\n"
        "| Bubble | O(n) | O(n^2) | O(n^2) | O(1) | Yes |\n"
        "| Selection | O(n^2) | O(n^2) | O(n^2) | O(1) | No |\n"
        "| Insertion | O(n) | O(n^2) | O(n^2) | O(1) | Yes |\n"
        "| Merge | O(n log n) | O(n log n) | O(n log n) | O(n) | Yes |\n"
        "| Quick | O(n log n) | O(n log n) | O(n^2) | O(log n) | No |\n"
        "| Heap | O(n log n) | O(n log n) | O(n log n) | O(1) | No |\n"
        "| Counting | O(n+k) | O(n+k) | O(n+k) | O(k) | Yes |\n"
        "| Radix | O(nk) | O(nk) | O(nk) | O(n+k) | Yes |\n"
        "| Timsort | O(n) | O(n log n) | O(n log n) | O(n) | Yes |"),
    *example('''import time, random

def time_sort(fn, arr_factory, n, label):
    arr = arr_factory(n)
    t = time.perf_counter()
    fn(arr)
    return time.perf_counter() - t

def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(n-1-i):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]; swapped = True
        if not swapped: break

def insertion_sort(arr):
    for i in range(1, len(arr)):
        key = arr[i]; j = i - 1
        while j >= 0 and arr[j] > key:
            arr[j+1] = arr[j]; j -= 1
        arr[j+1] = key

# Compare on random arrays
import random
for n in [100, 1000, 5000]:
    rand = lambda n: random.sample(range(n*2), n)
    tb = time_sort(bubble_sort,    rand, n, "bubble")
    ti = time_sort(insertion_sort, rand, n, "insertion")
    ts = time_sort(sorted,         rand, n, "timsort")
    print(f"n={n:5d}: bubble={tb*1000:7.1f}ms  insertion={ti*1000:7.1f}ms  timsort={ts*1000:.3f}ms")'''),
    DIVIDER,

    section(2, "Merge sort and quick sort",
        "The two most important comparison-based sorting algorithms."),
    *example('''# Merge sort — O(n log n), O(n) space, stable
def merge_sort(arr):
    if len(arr) <= 1: return arr
    mid = len(arr) // 2
    left  = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return merge(left, right)

def merge(left, right):
    result = []; i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]: result.append(left[i]); i += 1
        else:                    result.append(right[j]); j += 1
    return result + left[i:] + right[j:]

# Quick sort — O(n log n) average, O(n^2) worst, O(1) extra space
def quick_sort(arr, lo=0, hi=None):
    if hi is None: hi = len(arr) - 1
    if lo < hi:
        pivot = partition(arr, lo, hi)
        quick_sort(arr, lo, pivot - 1)
        quick_sort(arr, pivot + 1, hi)

def partition(arr, lo, hi):
    # Median-of-three pivot
    mid = (lo + hi) // 2
    if arr[lo] > arr[mid]: arr[lo], arr[mid] = arr[mid], arr[lo]
    if arr[lo] > arr[hi]:  arr[lo], arr[hi]  = arr[hi],  arr[lo]
    if arr[mid] > arr[hi]: arr[mid], arr[hi] = arr[hi],  arr[mid]
    pivot = arr[mid]; arr[mid], arr[hi] = arr[hi], arr[mid]
    i = lo - 1
    for j in range(lo, hi):
        if arr[j] <= pivot:
            i += 1; arr[i], arr[j] = arr[j], arr[i]
    arr[i+1], arr[hi] = arr[hi], arr[i+1]
    return i + 1

import random
arr = random.sample(range(50), 10)
print(f"Original   : {arr}")
ms_arr = merge_sort(arr[:])
print(f"Merge sort : {ms_arr}")
qs_arr = arr[:]
quick_sort(qs_arr)
print(f"Quick sort : {qs_arr}")

# Count inversions using merge sort
def count_inversions(arr):
    if len(arr) <= 1: return arr, 0
    mid = len(arr) // 2
    left, li  = count_inversions(arr[:mid])
    right, ri = count_inversions(arr[mid:])
    merged = []; count = li + ri; i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]: merged.append(left[i]); i += 1
        else: merged.append(right[j]); count += len(left)-i; j += 1
    merged += left[i:] + right[j:]
    return merged, count

_, inv = count_inversions([3, 1, 2, 5, 4])
print(f"Inversions in [3,1,2,5,4]: {inv}")   # 3'''),
    DIVIDER,

    section(3, "Non-comparison sorts",
        "Break the O(n log n) lower bound by exploiting structure in the data."),
    *example('''# Counting sort — O(n + k), stable, only for non-negative integers
def counting_sort(arr, max_val=None):
    if not arr: return arr
    if max_val is None: max_val = max(arr)
    count = [0] * (max_val + 1)
    for x in arr: count[x] += 1
    result = []
    for val, cnt in enumerate(count):
        result.extend([val] * cnt)
    return result

arr = [4, 2, 2, 8, 3, 3, 1]
print(f"Counting sort: {counting_sort(arr)}")

# Radix sort — O(nk) where k = number of digits
def radix_sort(arr):
    if not arr: return arr
    max_val = max(arr)
    exp = 1
    while max_val // exp > 0:
        arr = counting_sort_by_digit(arr, exp)
        exp *= 10
    return arr

def counting_sort_by_digit(arr, exp):
    n      = len(arr)
    output = [0] * n
    count  = [0] * 10
    for num in arr: count[(num // exp) % 10] += 1
    for i in range(1, 10): count[i] += count[i-1]
    for i in range(n-1, -1, -1):
        idx = (arr[i] // exp) % 10
        output[count[idx]-1] = arr[i]
        count[idx] -= 1
    return output

arr = [170, 45, 75, 90, 802, 24, 2, 66]
print(f"Radix sort: {radix_sort(arr)}")

# Bucket sort — O(n) average for uniform distribution
def bucket_sort(arr, n_buckets=10):
    if not arr: return arr
    min_v, max_v = min(arr), max(arr)
    span = (max_v - min_v) / n_buckets + 1e-9
    buckets = [[] for _ in range(n_buckets)]
    for x in arr:
        i = int((x - min_v) / span)
        buckets[i].append(x)
    result = []
    for b in buckets: result.extend(sorted(b))
    return result

arr = [0.78, 0.17, 0.39, 0.26, 0.72, 0.94, 0.21, 0.12]
print(f"Bucket sort: {bucket_sort(arr)}")'''),
    DIVIDER,

    section(4, "Python sort in practice",
        "Use Python's `sorted()` and `.sort()` — Timsort is best in practice."),
    *example('''from functools import cmp_to_key
import operator

# Custom key function
students = [
    {"name": "Alice", "grade": 88, "age": 20},
    {"name": "Bob",   "grade": 92, "age": 19},
    {"name": "Carol", "grade": 88, "age": 22},
    {"name": "Dave",  "grade": 76, "age": 21},
]

# Sort by grade descending, then name ascending
by_grade = sorted(students, key=lambda s: (-s["grade"], s["name"]))
print("By grade desc, name asc:")
for s in by_grade: print(f"  {s['name']:6s} grade={s['grade']} age={s['age']}")

# Sort tuples
points = [(3,4),(1,2),(3,1),(2,5)]
print(f"Sorted points: {sorted(points)}")                                 # default: by x then y
print(f"By distance  : {sorted(points, key=lambda p: p[0]**2 + p[1]**2)}")

# Custom comparator (rarely needed — prefer key functions)
from functools import cmp_to_key
def largest_number_cmp(a, b):
    """For 'largest number' problem: compare ab vs ba."""
    ab, ba = str(a)+str(b), str(b)+str(a)
    return -1 if ab > ba else (1 if ab < ba else 0)

nums = [3, 30, 34, 5, 9]
result = sorted(nums, key=cmp_to_key(largest_number_cmp))
print(f"Largest number from {nums}: {''.join(map(str,result))}")  # 9534330

# Stable sort guarantee
data = [(1,'b'),(1,'a'),(2,'c'),(1,'c')]
print(f"Stable sort (key=first): {sorted(data, key=lambda x: x[0])}")'''),

    tricks([
        "For nearly-sorted data, insertion sort beats merge sort — adaptive O(n) best case.",
        "Quick sort with median-of-three pivot avoids O(n^2) on sorted input.",
        "Python's `sorted()` and `.sort()` are Timsort — use them unless you need something specific.",
        "Partial sort: `heapq.nsmallest(k, arr)` is O(n log k) — better than full sort for small k.",
        "For string sorting: `sorted(strs, key=lambda s: s.lower())` — case-insensitive.",
    ]),

    facts([
        "Timsort was designed by Tim Peters for Python in 2002 — now used in Java, Android, Swift.",
        "No comparison-based sort can be faster than O(n log n) worst case — information-theoretic lower bound.",
        "Introsort (used in C++ std::sort) is quicksort + heapsort + insertion sort hybrid.",
        "Merge sort is preferred for linked lists — no random access needed for merging.",
    ]),

    pitfalls([
        "Quick sort worst case O(n^2) on sorted input — always use random/median pivot.",
        "Counting sort requires knowing the range — impractical for large integer ranges.",
        "Stable sort matters when sorting objects by multiple keys in sequence.",
        "`arr.sort()` modifies in-place, `sorted(arr)` returns a new list — easy to confuse.",
    ]),

    *practice(
        warmup=[
            "Implement bubble sort — optimise to stop early if no swaps in a pass.",
            "Implement insertion sort — test on [3,1,4,1,5,9,2,6].",
        ],
        core=[
            "Implement merge sort with inversion count.",
            "Implement quick sort with median-of-three pivot.",
            "Sort an array of 0s, 1s, and 2s without extra space (Dutch national flag).",
            "Find the kth smallest element using quickselect — O(n) average.",
        ],
        challenge=[
            "Sort a nearly-sorted array (each element is at most k positions away) — O(n log k).",
            "External sort: merge k sorted files of total n records into one sorted output.",
            "Sort a linked list in O(n log n) using bottom-up merge sort.",
        ],
    ),
    solutions("""import random

# Dutch national flag (sort 0s, 1s, 2s)
def dutch_flag(arr):
    lo=mid=0; hi=len(arr)-1
    while mid<=hi:
        if arr[mid]==0: arr[lo],arr[mid]=arr[mid],arr[lo]; lo+=1; mid+=1
        elif arr[mid]==1: mid+=1
        else: arr[mid],arr[hi]=arr[hi],arr[mid]; hi-=1

a=[2,0,2,1,1,0]; dutch_flag(a); print(a)  # [0,0,1,1,2,2]

# Quickselect kth smallest O(n) average
def quickselect(arr, k):
    arr=arr[:]
    def select(lo,hi):
        if lo==hi: return arr[lo]
        pivot_i=random.randint(lo,hi)
        arr[pivot_i],arr[hi]=arr[hi],arr[pivot_i]
        pivot=arr[hi]; i=lo
        for j in range(lo,hi):
            if arr[j]<=pivot: arr[i],arr[j]=arr[j],arr[i]; i+=1
        arr[i],arr[hi]=arr[hi],arr[i]
        if i==k: return arr[i]
        elif k<i: return select(lo,i-1)
        else: return select(i+1,hi)
    return select(0,len(arr)-1)

arr=[3,2,1,5,6,4]
for k in range(1,7): print(f'kth={k}: {quickselect(arr,k-1)}')

# K-sorted array (each element at most k positions from sorted)
import heapq
def sort_k_sorted(arr, k):
    heap=arr[:k+1]; heapq.heapify(heap)
    result=[]
    for i in range(k+1,len(arr)):
        result.append(heapq.heapreplace(heap,arr[i]))
    while heap: result.append(heapq.heappop(heap))
    return result

arr=[6,5,3,2,8,10,9]; k=3
print(sort_k_sorted(arr,k))  # sorted
"""),

    quiz([
        ("Why is merge sort O(n) space?", "It needs temporary arrays during the merge step. Each level of recursion uses O(n) total — can't merge in-place without significant complexity."),
        ("Quick sort worst case — when?", "Already sorted or reverse-sorted input with a naive first/last pivot. Fix with randomised or median-of-three pivot selection."),
        ("When to use counting sort?", "When values are non-negative integers in a small range [0, k]. Time and space O(n+k) — beats comparison sorts when k = O(n)."),
        ("Python sort stability?", "Python's sort is stable (Timsort). Equal elements maintain their original relative order. Important for multi-key sorting."),
    ]),

    recap([
        "Merge sort: O(n log n) stable — divide, recurse, merge. Best for linked lists.",
        "Quick sort: O(n log n) average, O(1) extra — randomise pivot to avoid worst case.",
        "Non-comparison: counting O(n+k), radix O(nk) — beat O(n log n) for integer keys.",
        "Python `.sort()` = Timsort — adaptive, stable, O(n log n) — always use in practice.",
    ]),

    next_lesson("12", "Searching Algorithms"),
])


# =============================================================================
# 12 — Searching Algorithms
# =============================================================================
build_notebook("12_Searching_Algorithms.ipynb", [
    banner("12", "Searching Algorithms",
           "Binary search — the most misunderstood O(log n) algorithm. Master every variant.",
           learn=[
               "Linear search — O(n)",
               "Binary search — iterative and recursive",
               "Binary search variants: first/last occurrence, lower/upper bound",
               "Search in rotated sorted array",
               "Binary search on answer (search space)",
               "Ternary search",
           ],
           prereq=["Arrays", "Complexity Analysis"]),
    DIVIDER,

    section(1, "Binary search fundamentals",
        "Binary search requires a **monotone predicate** — elements satisfying the condition form a contiguous block."),
    *example('''# Classic binary search — O(log n)
def binary_search(arr, target):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = lo + (hi - lo) // 2    # avoid overflow (Python ints don't overflow, but good habit)
        if arr[mid] == target:   return mid
        elif arr[mid] < target:  lo = mid + 1
        else:                    hi = mid - 1
    return -1

arr = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
print(f"Search for 7: index {binary_search(arr, 7)}")    # 3
print(f"Search for 6: index {binary_search(arr, 6)}")    # -1
print()

# Python's bisect module
import bisect
arr2 = [1, 3, 5, 7, 9, 11]
print(f"bisect_left(7)  = {bisect.bisect_left(arr2, 7)}")   # 3 (insertion point <= target)
print(f"bisect_right(7) = {bisect.bisect_right(arr2, 7)}")  # 4 (insertion point > target)
print(f"bisect_left(6)  = {bisect.bisect_left(arr2, 6)}")   # 3 (where 6 would be inserted)
print()

# First and last occurrence
def first_occurrence(arr, target):
    lo, hi = 0, len(arr)-1; result = -1
    while lo <= hi:
        mid = (lo+hi)//2
        if arr[mid] == target: result = mid; hi = mid - 1   # keep searching left
        elif arr[mid] < target: lo = mid + 1
        else: hi = mid - 1
    return result

def last_occurrence(arr, target):
    lo, hi = 0, len(arr)-1; result = -1
    while lo <= hi:
        mid = (lo+hi)//2
        if arr[mid] == target: result = mid; lo = mid + 1   # keep searching right
        elif arr[mid] < target: lo = mid + 1
        else: hi = mid - 1
    return result

arr3 = [1, 2, 2, 2, 3, 4, 5]
print(f"First 2: {first_occurrence(arr3, 2)}")   # 1
print(f"Last  2: {last_occurrence(arr3, 2)}")    # 3
print(f"Count 2: {last_occurrence(arr3,2)-first_occurrence(arr3,2)+1}")  # 3'''),
    DIVIDER,

    section(2, "Rotated sorted array",
        "Binary search still works — determine which half is sorted on each step."),
    *example('''# Search in rotated sorted array — O(log n)
def search_rotated(arr, target):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == target: return mid
        # Left half is sorted
        if arr[lo] <= arr[mid]:
            if arr[lo] <= target < arr[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        # Right half is sorted
        else:
            if arr[mid] < target <= arr[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1

tests = [
    ([4,5,6,7,0,1,2], 0, 4),
    ([4,5,6,7,0,1,2], 3, -1),
    ([1], 0, -1),
]
for arr, target, expected in tests:
    result = search_rotated(arr, target)
    print(f"search({arr}, {target}) = {result}  (expected {expected})")

# Find rotation point
def find_min_rotated(arr):
    lo, hi = 0, len(arr) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if arr[mid] > arr[hi]: lo = mid + 1
        else: hi = mid
    return arr[lo]

arrays = [[4,5,6,7,0,1,2], [3,4,5,1,2], [1]]
for a in arrays:
    print(f"Minimum in {a}: {find_min_rotated(a)}")'''),
    DIVIDER,

    section(3, "Binary search on answer",
        "The most powerful pattern: binary search on the answer value, not the array."),
    *example('''# Pattern: binary search on answer
# Key insight: if answer x works, does x-1 also work? Then binary search.

# Capacity to ship packages within D days
def ship_within_days(weights, days):
    def can_ship(capacity):
        trips = 1; load = 0
        for w in weights:
            if load + w > capacity: trips += 1; load = 0
            load += w
        return trips <= days

    lo = max(weights)         # minimum: must carry heaviest package
    hi = sum(weights)         # maximum: carry all in one trip
    while lo < hi:
        mid = (lo + hi) // 2
        if can_ship(mid): hi = mid
        else: lo = mid + 1
    return lo

print(f"Min capacity [1,2,3,4,5,6,7,8,9,10] days=5: {ship_within_days([1,2,3,4,5,6,7,8,9,10], 5)}")  # 15

# Koko eating bananas
def min_eating_speed(piles, h):
    def can_eat(speed):
        import math
        return sum(math.ceil(p/speed) for p in piles) <= h

    lo, hi = 1, max(piles)
    while lo < hi:
        mid = (lo+hi)//2
        if can_eat(mid): hi = mid
        else: lo = mid+1
    return lo

print(f"Min speed for [3,6,7,11] h=8: {min_eating_speed([3,6,7,11], 8)}")  # 4

# Sqrt(x) without sqrt
def my_sqrt(x):
    if x < 2: return x
    lo, hi = 1, x // 2
    while lo <= hi:
        mid = (lo+hi)//2
        sq  = mid * mid
        if sq == x: return mid
        elif sq < x: lo = mid + 1
        else: hi = mid - 1
    return hi  # floor of sqrt

for n in [4, 8, 9, 16, 25, 26]:
    print(f"  sqrt({n}) = {my_sqrt(n)}")'''),
    DIVIDER,

    section(4, "Advanced binary search patterns",
        "Template for finding the leftmost/rightmost position satisfying a condition."),
    *example('''# Universal binary search template
def lower_bound(arr, target):
    """First index where arr[i] >= target. (bisect_left equivalent)"""
    lo, hi = 0, len(arr)
    while lo < hi:
        mid = (lo+hi)//2
        if arr[mid] < target: lo = mid+1
        else: hi = mid
    return lo  # lo == hi at the end

def upper_bound(arr, target):
    """First index where arr[i] > target. (bisect_right equivalent)"""
    lo, hi = 0, len(arr)
    while lo < hi:
        mid = (lo+hi)//2
        if arr[mid] <= target: lo = mid+1
        else: hi = mid
    return lo

arr = [1, 2, 2, 2, 3, 4, 5]
print(f"lower_bound(2) = {lower_bound(arr, 2)}")   # 1
print(f"upper_bound(2) = {upper_bound(arr, 2)}")   # 4
print(f"count of 2s    = {upper_bound(arr,2) - lower_bound(arr,2)}")  # 3
print()

# Peak element in bitonic array
def find_peak(arr):
    lo, hi = 0, len(arr)-1
    while lo < hi:
        mid = (lo+hi)//2
        if arr[mid] > arr[mid+1]: hi = mid
        else: lo = mid+1
    return lo

print(f"Peak index in [1,3,5,4,2]: {find_peak([1,3,5,4,2])}")  # 2
print(f"Peak index in [1,2,3,1  ]: {find_peak([1,2,3,1])}")    # 2

# Find in 2D sorted matrix (each row sorted, first of each row > last of previous)
def search_matrix(matrix, target):
    rows, cols = len(matrix), len(matrix[0])
    lo, hi = 0, rows*cols - 1
    while lo <= hi:
        mid = (lo+hi)//2
        val = matrix[mid//cols][mid%cols]
        if val == target: return True
        elif val < target: lo = mid+1
        else: hi = mid-1
    return False

mat = [[1,3,5,7],[10,11,16,20],[23,30,34,60]]
print(f"Search 3 in matrix: {search_matrix(mat, 3)}")    # True
print(f"Search 13 in matrix: {search_matrix(mat, 13)}")  # False'''),

    tricks([
        "Template: `lo=0, hi=len-1, while lo<=hi` for exact search; `lo=0, hi=len, while lo<hi` for bounds.",
        "Avoid integer overflow: `mid = lo + (hi-lo)//2` (irrelevant in Python but good habit).",
        "Binary search on answer: ask 'can we achieve X?' and binary search on X.",
        "`bisect.bisect_left(arr, x)` = lower_bound, `bisect.bisect_right(arr, x)` = upper_bound.",
        "Rotated array: one half is always sorted — determine which half and search in it.",
    ]),

    facts([
        "Binary search was published in 1946 — the first bug-free implementation took until 1962.",
        "Binary search underpins database indexes (B-trees), search in sorted files, and OS page tables.",
        "Python's `bisect` module is written in C and is extremely fast.",
        "Git bisect uses binary search to find the commit that introduced a bug.",
    ]),

    pitfalls([
        "Off-by-one: `while lo <= hi` for exact search, `while lo < hi` for boundary search.",
        "Not handling duplicates: first/last occurrence requires different update strategies.",
        "Binary search requires sorted (or monotone predicate) — validate this assumption.",
        "Integer overflow in other languages: `mid = lo + (hi-lo)//2`, not `(lo+hi)//2`.",
    ]),

    *practice(
        warmup=[
            "Implement binary search iteratively and recursively.",
            "Find the first and last occurrence of a target in a sorted array.",
            "Find the insertion position of a target in a sorted array (lower bound).",
        ],
        core=[
            "Search in a rotated sorted array — O(log n).",
            "Find minimum element in rotated sorted array.",
            "Binary search on answer: find the minimum capacity to ship packages in D days.",
            "Aggressive cows: place C cows in N stalls to maximise minimum distance between cows.",
        ],
        challenge=[
            "Find median of two sorted arrays — O(log(min(m,n))).",
            "Kth smallest element in a sorted matrix — binary search on value.",
            "Split array largest sum: minimise the largest sum of k subarrays.",
        ],
    ),
    solutions("""import bisect, math

# Aggressive cows
def aggressive_cows(stalls, c):
    stalls=sorted(stalls)
    def can_place(min_dist):
        count=1; last=stalls[0]
        for s in stalls[1:]:
            if s-last>=min_dist: count+=1; last=s
        return count>=c
    lo,hi=1,stalls[-1]-stalls[0]
    while lo<hi:
        mid=(lo+hi+1)//2
        if can_place(mid): lo=mid
        else: hi=mid-1
    return lo

print(aggressive_cows([1,2,4,8,9],3))  # 3

# Median of two sorted arrays O(log min(m,n))
def find_median_sorted(nums1, nums2):
    if len(nums1)>len(nums2): nums1,nums2=nums2,nums1
    m,n=len(nums1),len(nums2); lo,hi=0,m
    while lo<=hi:
        i=(lo+hi)//2; j=(m+n+1)//2-i
        lmax1=float('-inf') if i==0 else nums1[i-1]
        rmin1=float('inf')  if i==m else nums1[i]
        lmax2=float('-inf') if j==0 else nums2[j-1]
        rmin2=float('inf')  if j==n else nums2[j]
        if lmax1<=rmin2 and lmax2<=rmin1:
            if (m+n)%2: return float(max(lmax1,lmax2))
            return (max(lmax1,lmax2)+min(rmin1,rmin2))/2
        elif lmax1>rmin2: hi=i-1
        else: lo=i+1

print(find_median_sorted([1,3],[2]))      # 2.0
print(find_median_sorted([1,2],[3,4]))    # 2.5

# Split array largest sum
def split_array(nums,k):
    def can_split(mid):
        parts=1; curr=0
        for n in nums:
            if curr+n>mid: parts+=1; curr=0
            curr+=n
        return parts<=k
    lo,hi=max(nums),sum(nums)
    while lo<hi:
        mid=(lo+hi)//2
        if can_split(mid): hi=mid
        else: lo=mid+1
    return lo

print(split_array([7,2,5,10,8],2))  # 18
"""),

    quiz([
        ("Binary search template — `while lo<=hi` vs `while lo<hi`?", "lo<=hi: exact target search, returns -1 if not found. lo<hi: boundary/lower-bound search — at end lo==hi pointing to answer. Use lo<hi for first/last occurrence patterns."),
        ("Binary search on answer — key insight?", "If the answer satisfies a monotone condition (feasible for x implies feasible for x+1 or vice versa), binary search on the answer space instead of the array."),
        ("How to search in rotated sorted array?", "One half is always sorted. Check which half, then decide if target is in that half. Navigate accordingly."),
        ("bisect_left vs bisect_right?", "bisect_left: leftmost position to insert (first index >= target). bisect_right: rightmost position (first index > target). Difference = count of target in array."),
    ]),

    recap([
        "Binary search: O(log n) — requires sorted array or monotone predicate.",
        "Variants: first/last occurrence (continue searching after match), lower/upper bound.",
        "Rotated array: one half always sorted — use to navigate correctly.",
        "Binary search on answer: binary search the answer space, verify with O(n) feasibility check.",
    ]),

    next_lesson("13", "Recursion and Backtracking"),
])


# =============================================================================
# 13 — Recursion and Backtracking
# =============================================================================
build_notebook("13_Recursion_Backtracking.ipynb", [
    banner("13", "Recursion and Backtracking",
           "Elegant problem decomposition — subsets, permutations, N-queens, Sudoku.",
           learn=[
               "Recursion: base case, recursive case, call stack",
               "Memoisation vs tabulation preview",
               "Backtracking template: choose, explore, unchoose",
               "Subsets and powerset generation",
               "Permutations and combinations",
               "Constraint satisfaction: N-queens, Sudoku solver",
           ],
           prereq=["Complexity Analysis", "Arrays"]),
    DIVIDER,

    section(1, "Recursion fundamentals",
        "Every recursive solution has:  \n"
        "1. **Base case** — stop recursing  \n"
        "2. **Recursive case** — smaller subproblem  \n"
        "3. **Progress** — guaranteed to reach base case"),
    *example('''import sys
sys.setrecursionlimit(10000)

# Classic recursion examples
def factorial(n):
    if n <= 1: return 1              # base case
    return n * factorial(n - 1)      # recursive case

def fibonacci_naive(n):
    if n <= 1: return n
    return fibonacci_naive(n-1) + fibonacci_naive(n-2)  # O(2^n)!

def fibonacci_memo(n, memo={}):
    if n <= 1: return n
    if n in memo: return memo[n]
    memo[n] = fibonacci_memo(n-1, memo) + fibonacci_memo(n-2, memo)
    return memo[n]

# Tower of Hanoi
def hanoi(n, src, dst, aux):
    if n == 1:
        print(f"  Move disk 1 from {src} to {dst}")
        return
    hanoi(n-1, src, aux, dst)
    print(f"  Move disk {n} from {src} to {dst}")
    hanoi(n-1, aux, dst, src)

print("Factorial 10:", factorial(10))
print("Fib 30 (naive):", fibonacci_naive(20))  # slow for large n
print("Fib 30 (memo):", fibonacci_memo(50))
print()
print("Hanoi 3 disks:")
hanoi(3, 'A', 'C', 'B')

import time
n = 30
t1 = time.perf_counter(); fibonacci_naive(n); t1 = time.perf_counter()-t1
t2 = time.perf_counter(); fibonacci_memo(n);  t2 = time.perf_counter()-t2
print(f"\\nFib({n}) naive={t1*1000:.1f}ms, memo={t2*1000:.3f}ms, speedup={t1/t2:.0f}x")'''),
    DIVIDER,

    section(2, "Backtracking template",
        "**Choose → Explore → Unchoose** — try all options, undo bad choices."),
    *example('''# Backtracking template
def backtrack(state, choices, result):
    if is_complete(state):          # base case
        result.append(state[:])     # copy current state
        return
    for choice in choices:
        if is_valid(state, choice): # constraint check
            state.append(choice)    # choose
            backtrack(state, choices, result)  # explore
            state.pop()             # unchoose (backtrack)

# Subsets / Power set
def subsets(nums):
    result = []
    def backtrack(start, current):
        result.append(current[:])   # add current subset (including empty)
        for i in range(start, len(nums)):
            current.append(nums[i])             # choose
            backtrack(i + 1, current)           # explore
            current.pop()                       # unchoose
    backtrack(0, [])
    return result

print("Subsets of [1,2,3]:")
for s in subsets([1, 2, 3]):
    print(f"  {s}")

# Subsets with duplicates
def subsets_with_dup(nums):
    nums.sort()
    result = []
    def backtrack(start, current):
        result.append(current[:])
        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i-1]: continue  # skip duplicates
            current.append(nums[i])
            backtrack(i+1, current)
            current.pop()
    backtrack(0, [])
    return result

print(f"Subsets of [1,2,2]: {subsets_with_dup([1,2,2])}")'''),
    DIVIDER,

    section(3, "Permutations and combinations",
        "Generate all arrangements and selections."),
    *example('''# Permutations
def permutations(nums):
    result = []
    def backtrack(current, remaining):
        if not remaining:
            result.append(current[:]); return
        for i, num in enumerate(remaining):
            current.append(num)
            backtrack(current, remaining[:i] + remaining[i+1:])
            current.pop()
    backtrack([], nums)
    return result

print(f"Permutations of [1,2,3]: {permutations([1,2,3])}")
print(f"Count: {len(permutations([1,2,3]))}")  # 3! = 6
print()

# Permutations with duplicates — use swap-based backtracking
def permutations_unique(nums):
    nums.sort()
    result = []
    def backtrack(start):
        if start == len(nums): result.append(nums[:]); return
        seen = set()
        for i in range(start, len(nums)):
            if nums[i] in seen: continue
            seen.add(nums[i])
            nums[start], nums[i] = nums[i], nums[start]
            backtrack(start + 1)
            nums[start], nums[i] = nums[i], nums[start]
    backtrack(0)
    return result

print(f"Unique perms of [1,1,2]: {permutations_unique([1,1,2])}")
print()

# Combinations (n choose k)
def combinations(n, k):
    result = []
    def backtrack(start, current):
        if len(current) == k:
            result.append(current[:]); return
        for i in range(start, n+1):
            current.append(i)
            backtrack(i+1, current)
            current.pop()
    backtrack(1, [])
    return result

print(f"C(4,2) = {combinations(4,2)}")
print(f"Count  = {len(combinations(4,2))}")  # 6

# Combination sum (with reuse)
def combination_sum(candidates, target):
    candidates.sort()
    result = []
    def backtrack(start, current, remaining):
        if remaining == 0: result.append(current[:]); return
        for i in range(start, len(candidates)):
            if candidates[i] > remaining: break
            current.append(candidates[i])
            backtrack(i, current, remaining - candidates[i])  # i not i+1 = allow reuse
            current.pop()
    backtrack(0, [], target)
    return result

print(f"Combination sum [2,3,6,7] target=7: {combination_sum([2,3,6,7], 7)}")'''),
    DIVIDER,

    section(4, "Constraint satisfaction",
        "N-queens and Sudoku — classic backtracking applications."),
    *example('''# N-Queens
def solve_n_queens(n):
    cols = set(); diag1 = set(); diag2 = set()
    board = []
    result = []

    def backtrack(row):
        if row == n:
            result.append(["."*c + "Q" + "."*(n-c-1) for c in board])
            return
        for col in range(n):
            if col in cols or (row-col) in diag1 or (row+col) in diag2:
                continue
            cols.add(col); diag1.add(row-col); diag2.add(row+col)
            board.append(col)
            backtrack(row + 1)
            cols.remove(col); diag1.remove(row-col); diag2.remove(row+col)
            board.pop()

    backtrack(0)
    return result

solutions_4 = solve_n_queens(4)
print(f"N-Queens (n=4): {len(solutions_4)} solutions")
for row in solutions_4[0]: print(f"  {row}")
print()

# Count solutions for different n
for n in range(1, 9):
    count = len(solve_n_queens(n))
    print(f"  N={n}: {count} solutions")'''),

    tricks([
        "Always append a copy (`current[:]`) to result — the list is mutated by backtracking.",
        "Prune early: sort candidates and `break` when current choice exceeds remaining budget.",
        "Skip duplicates in sorted input: `if i > start and nums[i] == nums[i-1]: continue`.",
        "N-Queens: track columns, diagonals (row-col), anti-diagonals (row+col) in sets for O(1) check.",
        "`sys.setrecursionlimit(n)` — increase Python's default 1000 for deep recursion.",
    ]),

    facts([
        "Backtracking was named by D.H. Lehmer in 1950 — used for chess playing programs.",
        "The N-queens problem has 2,279,184 solutions for n=15.",
        "Sudoku solvers using backtracking typically solve any puzzle in under 1ms.",
        "Generating all subsets of n elements requires O(2^n) time and space — exponential.",
    ]),

    pitfalls([
        "Forgetting to copy state: `result.append(current)` appends a reference — use `current[:]`.",
        "Mutating the input: sort inside backtrack only if you can reset — prefer sorting once upfront.",
        "Stack overflow: deep recursion in Python hits default limit of 1000 calls.",
        "No pruning: backtracking without constraints is just brute force — always add early termination.",
    ]),

    *practice(
        warmup=[
            "Generate all subsets of [1,2,3] using backtracking.",
            "Generate all permutations of [1,2,3].",
            "Generate all combinations of n=4, k=2.",
        ],
        core=[
            "Combination sum: find all combinations summing to target (elements reusable).",
            "Word search: find if word exists in 2D character grid.",
            "Generate all valid parentheses combinations for n pairs.",
            "Letter combinations of a phone number (2-9).",
        ],
        challenge=[
            "N-Queens: place N queens so none attack each other — return all solutions.",
            "Sudoku solver: fill a 9x9 board satisfying Sudoku rules.",
            "Palindrome partitioning: partition a string such that every part is a palindrome.",
        ],
    ),
    solutions("""# Valid parentheses
def gen_parens(n):
    result=[]
    def bt(s,open,close):
        if len(s)==2*n: result.append(s); return
        if open<n: bt(s+'(',open+1,close)
        if close<open: bt(s+')',open,close+1)
    bt('',0,0); return result
print(gen_parens(3))

# Word search
def word_search(board,word):
    rows,cols=len(board),len(board[0])
    def dfs(r,c,i):
        if i==len(word): return True
        if not(0<=r<rows and 0<=c<cols) or board[r][c]!=word[i]: return False
        tmp=board[r][c]; board[r][c]='#'
        found=any(dfs(r+dr,c+dc,i+1) for dr,dc in[(0,1),(0,-1),(1,0),(-1,0)])
        board[r][c]=tmp; return found
    return any(dfs(r,c,0) for r in range(rows) for c in range(cols))

board=[['A','B','C','E'],['S','F','C','S'],['A','D','E','E']]
print(word_search(board,'ABCCED'))  # True

# Palindrome partitioning
def palindrome_part(s):
    result=[]
    def bt(start,path):
        if start==len(s): result.append(path[:]); return
        for end in range(start+1,len(s)+1):
            sub=s[start:end]
            if sub==sub[::-1]: path.append(sub); bt(end,path); path.pop()
    bt(0,[]); return result
print(palindrome_part('aab'))  # [['a','a','b'],['aa','b']]
"""),

    quiz([
        ("Backtracking time complexity?", "Worst case O(b^d) where b=branching factor, d=depth. With pruning, much better in practice. Subsets=O(2^n), permutations=O(n!)."),
        ("Choose-Explore-Unchoose pattern?", "Choose: add element to current solution. Explore: recurse with updated state. Unchoose: remove element to restore state for trying the next option."),
        ("How to avoid duplicate subsets/permutations?", "Sort input first. In the loop, skip `if i > start and nums[i] == nums[i-1]`. The `i > start` ensures we only skip duplicates at the same recursion level."),
        ("Why copy state in result.append?", "The current list is modified in-place during backtracking. Without copying, all entries in result point to the same (now empty) list."),
    ]),

    recap([
        "Recursion: base case + recursive case — ensure progress toward base case.",
        "Backtracking: choose → explore → unchoose — exhaustive search with pruning.",
        "Subsets/permutations/combinations — all use same backtracking template.",
        "Prune early: sort + break when constraint violated. Copy state when adding to result.",
    ]),

    next_lesson("14", "Dynamic Programming"),
])


# =============================================================================
# 14 — Dynamic Programming
# =============================================================================
build_notebook("14_Dynamic_Programming.ipynb", [
    banner("14", "Dynamic Programming",
           "Turn exponential into polynomial — memoisation, tabulation, and DP patterns.",
           learn=[
               "When to use DP: overlapping subproblems + optimal substructure",
               "Top-down (memoisation) vs bottom-up (tabulation)",
               "Classic 1D DP: Fibonacci, climbing stairs, house robber",
               "2D DP: grid paths, longest common subsequence, edit distance",
               "Knapsack problem and variants",
               "DP on strings: palindromic substrings",
           ],
           prereq=["Recursion and Backtracking", "Arrays"]),
    DIVIDER,

    section(1, "DP fundamentals",
        "DP applies when a problem has:  \n"
        "1. **Overlapping subproblems** — same subproblem computed multiple times  \n"
        "2. **Optimal substructure** — optimal solution built from optimal sub-solutions  \n\n"
        "Two approaches:  \n"
        "- **Top-down (memoisation)**: recursive + cache results  \n"
        "- **Bottom-up (tabulation)**: iterative, fill table from small to large"),
    *example('''from functools import lru_cache
import time

# Fibonacci: exponential -> linear
def fib_recursive(n):
    if n <= 1: return n
    return fib_recursive(n-1) + fib_recursive(n-2)  # O(2^n)

@lru_cache(maxsize=None)
def fib_memo(n):                                     # O(n) with cache
    if n <= 1: return n
    return fib_memo(n-1) + fib_memo(n-2)

def fib_dp(n):                                       # O(n) time, O(1) space
    if n <= 1: return n
    a, b = 0, 1
    for _ in range(2, n+1):
        a, b = b, a + b
    return b

# Compare
n = 35
t1 = time.perf_counter(); fib_recursive(n); t1 = time.perf_counter()-t1
t2 = time.perf_counter(); fib_memo(n);     t2 = time.perf_counter()-t2
t3 = time.perf_counter(); fib_dp(n);       t3 = time.perf_counter()-t3

print(f"Fib({n}) = {fib_dp(n)}")
print(f"Recursive: {t1*1000:.1f}ms")
print(f"Memoised : {t2*1000:.3f}ms   speedup={t1/t2:.0f}x")
print(f"Tabulated: {t3*1000:.3f}ms   speedup={t1/t3:.0f}x")
print()

# Climbing stairs (Fib variant)
def climb_stairs(n):
    if n <= 2: return n
    a, b = 1, 2
    for _ in range(3, n+1): a, b = b, a+b
    return b

for n in [1, 2, 3, 4, 5, 10]:
    print(f"  climb_stairs({n}) = {climb_stairs(n)}")'''),
    DIVIDER,

    section(2, "1D DP patterns",
        "Linear DP — state depends only on previous elements."),
    *example('''# House robber — cannot rob adjacent houses
def rob(nums):
    if not nums: return 0
    if len(nums) == 1: return nums[0]
    prev2, prev1 = 0, 0
    for n in nums:
        curr  = max(prev1, prev2 + n)
        prev2 = prev1; prev1 = curr
    return prev1

print("House robber:")
for houses in [[1,2,3,1],[2,7,9,3,1],[2,1,1,2]]:
    print(f"  {houses} -> {rob(houses)}")
print()

# Longest Increasing Subsequence (LIS) — O(n^2)
def lis(nums):
    n = len(nums)
    dp = [1] * n
    for i in range(1, n):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)
    return max(dp)

# LIS — O(n log n) with patience sort
from bisect import bisect_left
def lis_nlogn(nums):
    tails = []
    for n in nums:
        pos = bisect_left(tails, n)
        if pos == len(tails): tails.append(n)
        else: tails[pos] = n
    return len(tails)

arr = [10, 9, 2, 5, 3, 7, 101, 18]
print(f"LIS of {arr}:")
print(f"  O(n^2) = {lis(arr)}")
print(f"  O(n log n) = {lis_nlogn(arr)}")
print()

# Coin change — minimum coins to make amount
def coin_change(coins, amount):
    dp = [float('inf')] * (amount + 1)
    dp[0] = 0
    for amt in range(1, amount + 1):
        for coin in coins:
            if coin <= amt:
                dp[amt] = min(dp[amt], dp[amt - coin] + 1)
    return dp[amount] if dp[amount] != float('inf') else -1

print("Coin change:")
for coins, amount in [([1,5,11], 15), ([2], 3), ([1,2,5], 11)]:
    print(f"  coins={coins} amount={amount} -> {coin_change(coins, amount)}")'''),
    DIVIDER,

    section(3, "2D DP",
        "Two-dimensional state — grid paths, string alignment."),
    *example('''# Unique paths in m x n grid (only right/down moves)
def unique_paths(m, n):
    dp = [[1]*n for _ in range(m)]
    for r in range(1, m):
        for c in range(1, n):
            dp[r][c] = dp[r-1][c] + dp[r][c-1]
    return dp[m-1][n-1]

print(f"Unique paths 3x7 = {unique_paths(3,7)}")  # 28
print()

# Longest Common Subsequence
def lcs(s1, s2):
    m, n = len(s1), len(s2)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(1, m+1):
        for j in range(1, n+1):
            if s1[i-1] == s2[j-1]:
                dp[i][j] = dp[i-1][j-1] + 1
            else:
                dp[i][j] = max(dp[i-1][j], dp[i][j-1])
    return dp[m][n]

pairs = [("abcde","ace"),("abc","abc"),("abc","def")]
for s1, s2 in pairs:
    print(f"  LCS({s1!r},{s2!r}) = {lcs(s1,s2)}")
print()

# Edit distance (Levenshtein)
def edit_distance(word1, word2):
    m, n = len(word1), len(word2)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1): dp[i][0] = i
    for j in range(n+1): dp[0][j] = j
    for i in range(1, m+1):
        for j in range(1, n+1):
            if word1[i-1] == word2[j-1]:
                dp[i][j] = dp[i-1][j-1]
            else:
                dp[i][j] = 1 + min(dp[i-1][j],    # delete
                                    dp[i][j-1],    # insert
                                    dp[i-1][j-1])  # replace
    return dp[m][n]

pairs = [("horse","ros"),("intention","execution")]
for w1, w2 in pairs:
    print(f"  edit_distance({w1!r},{w2!r}) = {edit_distance(w1,w2)}")'''),
    DIVIDER,

    section(4, "Knapsack problems",
        "Classic DP — fill a knapsack to maximise value."),
    *example('''# 0/1 Knapsack — each item used at most once
def knapsack_01(weights, values, capacity):
    n = len(weights)
    dp = [[0]*(capacity+1) for _ in range(n+1)]
    for i in range(1, n+1):
        for w in range(capacity+1):
            dp[i][w] = dp[i-1][w]
            if weights[i-1] <= w:
                dp[i][w] = max(dp[i][w], dp[i-1][w-weights[i-1]] + values[i-1])
    return dp[n][capacity]

weights = [1,3,4,5]; values = [1,4,5,7]; capacity = 7
print(f"0/1 Knapsack: {knapsack_01(weights, values, capacity)}")  # 9
print()

# Unbounded knapsack — each item used any number of times
def knapsack_unbounded(weights, values, capacity):
    dp = [0] * (capacity + 1)
    for w in range(1, capacity+1):
        for i in range(len(weights)):
            if weights[i] <= w:
                dp[w] = max(dp[w], dp[w-weights[i]] + values[i])
    return dp[capacity]

print(f"Unbounded Knapsack: {knapsack_unbounded(weights, values, capacity)}")
print()

# Partition equal subset sum (0/1 knapsack variant)
def can_partition(nums):
    total = sum(nums)
    if total % 2: return False
    target = total // 2
    dp = {0}
    for n in nums:
        dp = dp | {x + n for x in dp if x + n <= target}
    return target in dp

for nums in [[1,5,11,5],[1,2,3,5]]:
    print(f"  can_partition{nums} = {can_partition(nums)}")'''),

    tricks([
        "Top-down: add `@lru_cache(maxsize=None)` to any recursive function — instant memoisation.",
        "Space optimisation: 2D DP often reduces to 1D by processing one row at a time.",
        "Coin change / unbounded knapsack: process from left to right (allow reuse).",
        "0/1 knapsack: process inner loop right to left (or use 2D dp) to avoid reuse.",
        "LCS building block: used for diff tools, DNA sequence alignment, merge conflict resolution.",
    ]),

    facts([
        "DP was coined by Richard Bellman in 1953 — 'programming' meant planning, not coding.",
        "The Bellman-Ford algorithm and Floyd-Warshall are both DP algorithms.",
        "Edit distance (Levenshtein) is used in spell checkers, DNA alignment, git diff.",
        "The knapsack problem was studied since 1897 — still a research area for approximation algorithms.",
    ]),

    pitfalls([
        "Forgetting the base case: dp[0] = 0 for coin change, dp[i][0] = i for edit distance.",
        "Off-by-one: dp array size must be (n+1) x (m+1) for string/2D problems.",
        "0/1 vs unbounded knapsack: 0/1 requires right-to-left inner loop to prevent item reuse.",
        "Reconstructing the actual solution: track choices in a separate parent array.",
    ]),

    *practice(
        warmup=[
            "Implement Fibonacci with memoisation and tabulation.",
            "Climbing stairs: how many ways to climb n stairs (1 or 2 steps at a time)?",
            "Coin change: minimum coins to make amount using given denominations.",
        ],
        core=[
            "Longest Increasing Subsequence — O(n^2) DP, then O(n log n) with binary search.",
            "Unique paths in a grid with obstacles.",
            "Edit distance between two strings.",
            "Partition equal subset sum.",
        ],
        challenge=[
            "Longest palindromic subsequence.",
            "Burst balloons: maximum coins by bursting balloons strategically.",
            "Regular expression matching with . and * wildcards.",
        ],
    ),
    solutions("""from functools import lru_cache

# LCS + reconstruction
def lcs_reconstruct(s1,s2):
    m,n=len(s1),len(s2)
    dp=[[0]*(n+1) for _ in range(m+1)]
    for i in range(1,m+1):
        for j in range(1,n+1):
            if s1[i-1]==s2[j-1]: dp[i][j]=dp[i-1][j-1]+1
            else: dp[i][j]=max(dp[i-1][j],dp[i][j-1])
    # Reconstruct
    seq=[]; i,j=m,n
    while i>0 and j>0:
        if s1[i-1]==s2[j-1]: seq.append(s1[i-1]); i-=1; j-=1
        elif dp[i-1][j]>dp[i][j-1]: i-=1
        else: j-=1
    return dp[m][n],''.join(reversed(seq))

length,seq=lcs_reconstruct('ABCBDAB','BDCABA')
print(f'LCS length={length} sequence={seq!r}')

# Longest palindromic subsequence
def lps(s):
    n=len(s); dp=[[0]*n for _ in range(n)]
    for i in range(n): dp[i][i]=1
    for length in range(2,n+1):
        for i in range(n-length+1):
            j=i+length-1
            if s[i]==s[j]: dp[i][j]=dp[i+1][j-1]+2
            else: dp[i][j]=max(dp[i+1][j],dp[i][j-1])
    return dp[0][n-1]

print(lps('bbbab'))   # 4
print(lps('cbbd'))    # 2

# Regex matching
@lru_cache(maxsize=None)
def is_match(s,p):
    if not p: return not s
    first=bool(s) and p[0] in(s[0],'.')
    if len(p)>=2 and p[1]=='*':
        return is_match(s,p[2:]) or (first and is_match(s[1:],p))
    return first and is_match(s[1:],p[1:])

print(is_match('aa','a*'))   # True
print(is_match('ab','.*'))   # True
print(is_match('aab','c*a*b'))  # True
"""),

    quiz([
        ("DP vs recursion — key difference?", "Both use recursive subproblems. DP caches solutions (memoisation) or builds them bottom-up (tabulation) to avoid recomputing — converts O(2^n) to O(n) for Fibonacci."),
        ("When can you reduce 2D DP to 1D?", "When dp[i][j] only depends on dp[i-1][*] — the current row only needs the previous row. Process right-to-left to avoid using updated values (0/1 knapsack)."),
        ("Overlapping subproblems test?", "Draw the recursion tree — if identical subproblems appear multiple times, DP applies. E.g., Fib(5) calls Fib(3) from both Fib(4) and Fib(3)."),
        ("LCS vs edit distance relationship?", "Related: edit_distance = m+n - 2*LCS_length for substitutions only. Both use same 2D DP table structure."),
    ]),

    recap([
        "DP = overlapping subproblems + optimal substructure → cache/tabulate solutions.",
        "Top-down: @lru_cache on recursive function. Bottom-up: fill table iteratively.",
        "1D DP: Fibonacci, LIS, coin change, house robber — O(n) space → O(1) with rolling.",
        "2D DP: LCS, edit distance, knapsack — state = (i, j) from both sequences/dimensions.",
    ]),

    next_lesson("15", "Greedy Algorithms"),
])

print(f"\nDSA Part 2 (lessons 08-14) built in {ROOT.resolve()}")
