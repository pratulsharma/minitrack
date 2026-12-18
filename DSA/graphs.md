# Graphs: iterative interview patterns

[Back to the DSA index](README.md)

Graphs contain vertices and edges; a grid is an implicit graph of orthogonal neighbors. Run the shared setup before individual solutions. Snippets and their assertions can also run in order in one namespace. Unless stated otherwise, inputs are not mutated.

```python
from collections import deque

class GraphNode:
    def __init__(self, value, neighbors=None):
        self.value = value
        self.neighbors = list(neighbors) if neighbors is not None else []


class DisjointSet:
    def __init__(self, values):
        self.parent = {x: x for x in values}
        self.size = {x: 1 for x in self.parent}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size[b]
        return True

```

```text
A -- B -- C       Grid: 1 1 0
|    |                  0 1 0
D -- E                  0 0 1   (two islands)
```

```mermaid
flowchart TD
  A[Graph question] --> B{Need shortest unweighted distance?}
  B -->|Yes| C[BFS from one or many sources]
  B -->|No| D{Dependency or connectivity?}
  D -->|Prerequisites| E[Indegree queue]
  D -->|Dynamic undirected edges| F[Disjoint set]
  D -->|Reachability| G[DFS or BFS with visited]
```

## Pattern: Reachability and identity

**Invariant:** Each discovered vertex is marked before it is added to the worklist, so it is processed at most once. Cloning must distinguish objects by identity, not value.

```python
def reachable_pattern(graph, start):
    seen = {start}
    stack = [start]
    while stack:
        node = stack.pop()
        for neighbor in graph.get(node, []):
            if neighbor not in seen:
                seen.add(neighbor)
                stack.append(neighbor)
    return seen

assert reachable_pattern({0: [1], 1: [0]}, 0) == {0, 1}
```

| Questions | Why it applies |
|---|---|
| Q71, Q76 | Count separate reachable regions. |
| Q72 | Visit each original identity and connect its clone. |
| Q77 | Search in reverse from each ocean boundary. |

## Pattern: Breadth-first layers

**Invariant:** A FIFO queue processes discovered vertices in nondecreasing distance; mark on enqueue so first discovery is shortest in an unweighted graph. Multiple sources all start at distance zero.

```python
def distance_pattern(graph, start):
    distances = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph.get(node, []):
            if neighbor not in distances:
                distances[neighbor] = distances[node] + 1
                queue.append(neighbor)
    return distances

assert distance_pattern({0: [1], 1: [0]}, 0)[1] == 1
```

| Questions | Why it applies |
|---|---|
| Q73 | Spread from every initially rotten orange at once. |
| Q75 | First discovery gives the shortest path. |

## Pattern: Topological order

**Invariant:** The queue contains unprocessed courses with no remaining prerequisites. Removing one releases its outgoing edges.

```python
def topo_pattern(indegree, outgoing):
    degree = indegree[:]
    queue = deque(i for i, d in enumerate(degree) if d == 0)
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbor in outgoing[node]:
            degree[neighbor] -= 1
            if degree[neighbor] == 0:
                queue.append(neighbor)
    return order

assert topo_pattern([0, 1], [[1], []]) == [0, 1]
```

| Questions | Why it applies |
|---|---|
| Q74 | A cycle prevents all courses from being removed. |

## Pattern: Disjoint sets

**Invariant:** Two vertices share a representative exactly when processed undirected edges connect them. Union by size and iterative path compression keep trees shallow.

```python
assert DisjointSet([1, 2]).union(1, 2)
```

| Questions | Why it applies |
|---|---|
| Q78 | An edge whose endpoints already share a representative closes a cycle. |

<a id="q71"></a>
### Q71. Number of islands (medium)

**Goal:** Count groups of orthogonally adjacent `"1"` cells in a rectangular grid of strings `"0"` and `"1"`; do not mutate it.

**Example:** `[["1","1","0"],["0","1","0"],["0","0","1"]]` -> 2.

**Pattern:** [See the pattern](#pattern-reachability-and-identity).

**Try it:**
1. Scan every cell.
2. Start a search at each unseen land cell.
3. Mark each connected land neighbor before adding it.

<details>
<summary>Hint 1</summary>

Each new unseen land cell starts exactly one island.

</details>

<details>
<summary>Hint 2</summary>

Use a stack and a set of coordinate pairs.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def num_islands(grid):
    if not grid or not grid[0]:
        return 0
    rows, cols = len(grid), len(grid[0])
    seen = set()
    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != '1' or (r, c) in seen:
                continue
            count += 1
            seen.add((r, c))
            stack = [(r, c)]
            while stack:
                x, y = stack.pop()
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < rows and 0 <= ny < cols and grid[nx][ny] == '1' and (nx, ny) not in seen:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
    return count
```

```python
assert num_islands([['1','1','0'],['0','1','0'],['0','0','1']]) == 2
assert num_islands([]) == 0
assert num_islands([['0']]) == 0
```

</details>

**Complexity:** O(rows * cols) time and space.

**Edge cases:** Empty grid, all water, diagonal-only contact, and a single giant island.

**Interview explanation:** I count each unseen land cell as a new island and mark its entire component iteratively.

**Variation:** Count islands with diagonal adjacency too.

<a id="q72"></a>
### Q72. Clone graph (medium)

**Goal:** Return a deep structural clone of the reachable graph from a node, preserving neighbor order, duplicate edges and self-loops. Return `None` for `None`. Nodes can share values and may be unhashable or define equality. Values themselves are reused.

**Example:** A node with itself as neighbor becomes a distinct node whose neighbor is itself.

**Pattern:** [See the pattern](#pattern-reachability-and-identity).

**Try it:**
1. Map original object identities to clones.
2. Discover each neighbor once.
3. Append its clone for every original edge.

<details>
<summary>Hint 1</summary>

Values are not unique identifiers.

</details>

<details>
<summary>Hint 2</summary>

Use `id(node)` as the map key and retain originals while traversing.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def clone_graph(node):
    if node is None:
        return None
    clones = {id(node): GraphNode(node.value)}
    originals = {id(node): node}
    queue = deque([node])
    while queue:
        current = queue.popleft()
        for neighbor in current.neighbors:
            key = id(neighbor)
            if key not in clones:
                originals[key] = neighbor
                clones[key] = GraphNode(neighbor.value)
                queue.append(neighbor)
            clones[id(current)].neighbors.append(clones[key])
    return clones[id(node)]
```

```python
a = GraphNode(1)
a.neighbors = [a]
b = clone_graph(a)
assert b is not a and b.neighbors == [b]
assert clone_graph(None) is None
```

</details>

**Complexity:** O(V + E) time and space for reachable nodes and directed neighbor entries.

**Edge cases:** Cycles, duplicate values, unhashable/equal nodes, repeated edges, and self-loops.

**Interview explanation:** I allocate one clone per original identity, then copy each adjacency entry while traversing once.

**Variation:** Clone a graph with edge weights as well.

<a id="q73"></a>
### Q73. Rotting oranges (medium)

**Goal:** Return minutes until all fresh oranges rot, spreading orthogonally once per minute; return -1 if impossible. Grid values are 0 empty, 1 fresh, 2 rotten; it is not mutated.

**Example:** `[[2,1,1],[1,1,0],[0,1,1]]` -> 4.

**Pattern:** [See the pattern](#pattern-breadth-first-layers).

**Try it:**
1. Queue all rotten cells at minute zero.
2. Spread to each unseen fresh neighbor.
3. Return the last discovery minute or -1 if fresh remain.

<details>
<summary>Hint 1</summary>

All initial rotten cells spread simultaneously.

</details>

<details>
<summary>Hint 2</summary>

Store the minute with each queued coordinate.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def oranges_rotting(grid):
    if not grid or not grid[0]:
        return 0
    rows, cols = len(grid), len(grid[0])
    queue = deque()
    fresh = set()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 2:
                queue.append((r, c, 0))
            elif grid[r][c] == 1:
                fresh.add((r, c))
    minutes = 0
    while queue:
        r, c, minutes = queue.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            neighbor = (r + dr, c + dc)
            if neighbor in fresh:
                fresh.remove(neighbor)
                queue.append((neighbor[0], neighbor[1], minutes + 1))
    return -1 if fresh else minutes
```

```python
assert oranges_rotting([[2,1,1],[1,1,0],[0,1,1]]) == 4
assert oranges_rotting([[1]]) == -1
assert oranges_rotting([]) == 0
```

</details>

**Complexity:** O(rows * cols) time and space.

**Edge cases:** No fresh oranges, no rotten source, isolated fresh cells, and empty grids. Rectangular grids are assumed.

**Interview explanation:** I run a multi-source BFS so every orange receives its earliest possible infection minute.

**Variation:** Return the minute each cell becomes rotten.

<a id="q74"></a>
### Q74. Course schedule (medium)

**Goal:** Return whether all `n` courses numbered 0 through n-1 can be completed; each pair `[course, prerequisite]` gives a directed dependency. Duplicate pairs are allowed.

**Example:** `n=2`, `[[1,0]]` -> True; `[[1,0],[0,1]]` -> False.

**Pattern:** [See the pattern](#pattern-topological-order).

**Try it:**
1. Count incoming prerequisite edges.
2. Queue all zero-indegree courses.
3. Remove their outgoing edges and count processed courses.

<details>
<summary>Hint 1</summary>

A cycle leaves every course in it waiting.

</details>

<details>
<summary>Hint 2</summary>

Each duplicate edge contributes to and removes one indegree.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def can_finish(n, prerequisites):
    outgoing = [[] for _ in range(n)]
    indegree = [0] * n
    for course, prerequisite in prerequisites:
        outgoing[prerequisite].append(course)
        indegree[course] += 1
    queue = deque(i for i, degree in enumerate(indegree) if degree == 0)
    completed = 0
    while queue:
        course = queue.popleft()
        completed += 1
        for neighbor in outgoing[course]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                queue.append(neighbor)
    return completed == n
```

```python
assert can_finish(2, [[1, 0]])
assert not can_finish(2, [[1, 0], [0, 1]])
assert can_finish(0, []) and can_finish(2, [[1, 0], [1, 0]])
```

</details>

**Complexity:** O(V + E) time and space.

**Edge cases:** Zero courses, self-dependencies, disconnected courses, and duplicate edges. IDs must be valid.

**Interview explanation:** I repeatedly complete courses with no remaining prerequisites; any unprocessed courses imply a cycle.

**Variation:** Return one valid course ordering.

<a id="q75"></a>
### Q75. Shortest path in an unweighted graph (medium)

**Goal:** Given an adjacency mapping of hashable vertices, return a shortest path from start to target as a list, or `[]` if unreachable. Missing keys have no outgoing edges; start equals target gives `[start]`.

**Example:** `{0:[1,2], 1:[2]}`, 0 to 2 -> `[0,2]`.

**Pattern:** [See the pattern](#pattern-breadth-first-layers).

**Try it:**
1. Enqueue start and record its parent.
2. Discover each neighbor only once.
3. Follow parents backward from target and reverse.

<details>
<summary>Hint 1</summary>

BFS reaches a vertex with the fewest edges first.

</details>

<details>
<summary>Hint 2</summary>

A parent map is both a visited set and a way to rebuild the path.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def shortest_path(graph, start, target):
    parents = {start: None}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if node == target:
            path = []
            while node != start:
                path.append(node)
                node = parents[node]
            path.append(start)
            return path[::-1]
        for neighbor in graph.get(node, []):
            if neighbor not in parents:
                parents[neighbor] = node
                queue.append(neighbor)
    return []
```

```python
assert shortest_path({0: [1, 2], 1: [2]}, 0, 2) == [0, 2]
assert shortest_path({}, 1, 2) == []
assert shortest_path({}, None, None) == [None]
```

</details>

**Complexity:** O(V + E) time and O(V) space for reachable vertices and edges, including the returned path.

**Edge cases:** Start equals target, absent keys, cycles, and disconnected target. Adjacency direction is respected.

**Interview explanation:** I use BFS and record a parent on first discovery, then reconstruct a shortest route.

**Variation:** Return the number of shortest paths.

<a id="q76"></a>
### Q76. Connected components (medium)

**Goal:** Count components of an undirected graph with vertices `0..n-1` and an edge list; isolated vertices count.

**Example:** `n=5`, edges `[[0,1],[1,2],[3,4]]` -> 2.

**Pattern:** [See the pattern](#pattern-reachability-and-identity).

**Try it:**
1. Build both directions of every edge.
2. Search from every unseen vertex.
3. Increment the count for each new search.

<details>
<summary>Hint 1</summary>

An isolated vertex is a component.

</details>

<details>
<summary>Hint 2</summary>

Share one visited set across all searches.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def count_components(n, edges):
    graph = [[] for _ in range(n)]
    for a, b in edges:
        graph[a].append(b)
        graph[b].append(a)
    seen = set()
    count = 0
    for start in range(n):
        if start in seen:
            continue
        count += 1
        seen.add(start)
        stack = [start]
        while stack:
            node = stack.pop()
            for neighbor in graph[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
    return count
```

```python
assert count_components(5, [[0, 1], [1, 2], [3, 4]]) == 2
assert count_components(3, []) == 3
assert count_components(0, []) == 0
```

</details>

**Complexity:** O(V + E) time and space.

**Edge cases:** No vertices, isolated vertices, self-loops, and duplicate edges. IDs must be valid.

**Interview explanation:** I start one iterative search per unseen vertex and mark the whole component.

**Variation:** Return the vertices in each component.

<a id="q77"></a>
### Q77. Pacific Atlantic water flow (medium)

**Goal:** Return row/column tuples from which water can flow to both oceans by moving orthogonally to equal or lower heights. Pacific touches top and left; Atlantic touches bottom and right. Return row-major order without mutating heights.

**Example:** `[[1,2],[4,3]]` -> `[(0,1),(1,0),(1,1)]`.

**Pattern:** [See the pattern](#pattern-reachability-and-identity).

**Try it:**
1. Search backward from each ocean boundary.
2. Move to neighbors at least as high.
3. Intersect the two reachable sets.

<details>
<summary>Hint 1</summary>

Reverse the flow direction to avoid a search from every cell.

</details>

<details>
<summary>Hint 2</summary>

Run one multi-source search per ocean.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def pacific_atlantic(heights):
    if not heights or not heights[0]:
        return []
    rows, cols = len(heights), len(heights[0])

    def reachable(starts):
        seen = set(starts)
        stack = list(seen)
        while stack:
            r, c = stack.pop()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen and heights[nr][nc] >= heights[r][c]:
                    seen.add((nr, nc))
                    stack.append((nr, nc))
        return seen

    pacific = reachable([(0, c) for c in range(cols)] + [(r, 0) for r in range(rows)])
    atlantic = reachable([(rows - 1, c) for c in range(cols)] + [(r, cols - 1) for r in range(rows)])
    return [(r, c) for r in range(rows) for c in range(cols) if (r, c) in pacific and (r, c) in atlantic]
```

```python
assert pacific_atlantic([[1, 2], [4, 3]]) == [(0, 1), (1, 0), (1, 1)]
assert pacific_atlantic([[7]]) == [(0, 0)]
assert pacific_atlantic([]) == []
```

</details>

**Complexity:** O(rows * cols) time and space, including output.

**Edge cases:** Empty grid, one row or column, equal heights, and boundary corners. Rectangular grids are assumed.

**Interview explanation:** I reverse the downhill rule and intersect cells reachable from each ocean.

**Variation:** Return cells that reach either ocean.

<a id="q78"></a>
### Q78. Redundant connection (medium)

**Goal:** Given undirected edges with hashable labels, return the first edge whose endpoints were already connected by earlier edges, as a tuple; return `None` if none exists.

**Example:** `[[1,2],[1,3],[2,3]]` -> `(2,3)`.

**Pattern:** [See the pattern](#pattern-disjoint-sets).

**Try it:**
1. Initialize one set per vertex.
2. Find the representatives of each edge endpoints.
3. Return the first edge whose union fails.

<details>
<summary>Hint 1</summary>

An edge within one component creates a cycle.

</details>

<details>
<summary>Hint 2</summary>

Use union by size and iterative path compression.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def redundant_connection(edges):
    dsu = DisjointSet(x for edge in edges for x in edge)
    for a, b in edges:
        if not dsu.union(a, b):
            return (a, b)
    return None
```

```python
assert redundant_connection([[1, 2], [1, 3], [2, 3]]) == (2, 3)
assert redundant_connection([[1, 1]]) == (1, 1)
assert redundant_connection([]) is None
```

</details>

**Complexity:** O((V + E) alpha(V)) time and O(V) space, where alpha is inverse Ackermann.

**Edge cases:** Self-loops, parallel edges, disconnected input, and no cycle. Input is a re-iterable sequence.

**Interview explanation:** I union endpoints in order and return the first edge already connecting one component.

**Variation:** Find all edges that would close a cycle.

