# Trees for DSA Interviews: Learn the Patterns

[100-question roadmap](./README.md) | [Previous: stacks and queues](./stacks-queues.md) | [Next: graphs](./graphs.md)

Learn tree problems in Python, from fundamentals to hard interview questions. The solutions use **iteration**, a stack, or a queue instead of recursion.

The original local problem numbers are preserved. In the 100-question set,
Problems 1-12 are **Q59-Q70** respectively; use the mapping below to navigate.

## How to use this guide

1. Learn the concepts and trace the example tree by hand.
2. For each problem, read the goal and examples, then try the numbered steps without looking at the solution.
3. Open one hint at a time. Compare your attempt with the commented solution only after trying.
4. Test empty, single-node, balanced, and skewed trees. Explain your complexity aloud.
5. Revisit a problem later without looking and try its variation.

In VS Code, open Markdown Preview with `Cmd+Shift+V` to expand hints and answers. The source editor displays the hidden content.

## 1. Tree fundamentals

```text
             8          <- root, depth 0
           /   \
          3     10      <- children of 8
         / \      \
        1   6      14   <- 1, 6, 14 are leaves
```

- **Node:** stores a value and links to children. An **edge** connects a parent to a child.
- **Root:** the top node. A **leaf** has no children. A **subtree** is a node and all its descendants.
- **Binary tree:** each node has at most two children. It does **not** have to be sorted.
- **Binary search tree (BST):** every value in the left subtree is smaller than the node, and every value in the right subtree is larger. This guide's BST problems exclude duplicates.
- **Depth of a node:** number of edges from the root; the root has depth 0.
- **Height / maximum depth:** conventions vary. In this guide, maximum depth counts **nodes** on the longest root-to-leaf path: empty = 0, root alone = 1, and the example above = 3. Edge-based height would be 2 for that tree.
- **Balanced vs. skewed:** a balanced tree has relatively short paths; a skewed tree can be a chain. A tree with `n` nodes can have height `h = n`.

### A shared Python node

Use this definition and example tree to try the solutions. The examples below assume a proper tree: no cycles or shared child nodes.

```python
class TreeNode:
    def __init__(self, value, left=None, right=None):
        self.value = value
        self.left = left
        self.right = right


root = TreeNode(8,
    TreeNode(3, TreeNode(1), TreeNode(6)),
    TreeNode(10, None, TreeNode(14)),
)
```

## 2. Choose a pattern

```mermaid
flowchart TD
    A[Read the problem] --> B{What information is needed?}
    B -->|Levels or minimum edges| C[BFS: queue]
    B -->|Visit nodes or carry path data| D[DFS: stack]
    B -->|Sorted BST values| E[Iterative inorder: stack]
    B -->|Validate full BST ordering| F[DFS with bounds]
    B -->|Need child results before parent| G[Iterative postorder]
    B -->|Move toward parent or find ancestors| H[Parent map plus stack or queue]
```

| Pattern | Recognize it when... | Store | Examples |
|---|---|---|---|
| DFS preorder | Visit every node, or track depth/path | Stack of nodes or `(node, state)` | Preorder, maximum depth, path sum |
| BFS | Group nodes by level or seek shortest unweighted path | Queue of nodes | Level order, minimum depth |
| Inorder | Need BST values in sorted order | Stack and current node | Kth smallest, BST iteration |
| Bounds | Need to enforce rules from all ancestors | Stack of `(node, lower, upper)` | Validate BST |
| Postorder | Parent answer needs both child answers first | Stack with visited markers and results | Height, diameter, maximum path sum |
| Parent map | Need to move upward or compare ancestors | Child-to-parent dictionary | Lowest common ancestor |

**Time and space vocabulary:** `n` is node count, `h` is maximum depth in nodes, and `w` is maximum level width. In a binary tree, iterative DFS often uses `O(h)` stack space; BFS uses `O(w)` queue space. Both can be `O(n)` in the worst case. Count output storage separately when returning a list.

### Pattern memory cards

| Global questions | Local problems | Memory phrase and reusable code |
|---|---|---|
| [Q59](#q59), [Q60](#q60), [Q61](#q61) | 1-3 | "Stack the node with the state needed on arrival." See DFS card. |
| [Q62](#q62), [Q63](#q63) | 4-5 | "Freeze the level size before adding children." See BFS card. |
| [Q64](#q64), [Q65](#q65) | 6-7 | "Go left, pop, then go right." See inorder card. |
| [Q66](#q66) | 8 | "Carry every ancestor's bounds." The bounds solution is the reusable template. |
| [Q67](#q67), [Q68](#q68) | 9-10 | "Children return answers before the parent combines them." See postorder card. |
| [Q69](#q69) | 11 | "Remember parents, then walk upward." Reuse the parent-map construction in its solution. |
| [Q70](#q70) | 12 | "Record empty children to preserve shape." Reuse the BFS codec in its solution. |

#### DFS card: node plus state

This generator yields a node and its node-based depth. A **generator** uses
`yield` to produce one item at a time; the caller can process it without
building the whole result list. For path sum, replace depth with the path sum.

```python
def dfs_depth_pattern(root):
    stack = [(root, 1)] if root is not None else []
    while stack:
        node, depth = stack.pop()
        yield node, depth
        if node.right is not None:
            stack.append((node.right, depth + 1))
        if node.left is not None:
            stack.append((node.left, depth + 1))
```

#### BFS card: one level per loop

```python
from collections import deque


def bfs_level_pattern(root):
    queue = deque([root]) if root is not None else deque()
    while queue:
        level = []
        for _ in range(len(queue)):
            node = queue.popleft()
            level.append(node)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)
        yield level
```

#### Inorder card: sorted only for a BST

```python
def inorder_pattern(root):
    stack = []
    current = root
    while current is not None or stack:
        while current is not None:
            stack.append(current)
            current = current.left
        current = stack.pop()
        yield current
        current = current.right
```

#### Postorder card: defer the parent

```python
def postorder_pattern(root):
    stack = [(root, False)] if root is not None else []
    while stack:
        node, ready = stack.pop()
        if ready:
            yield node
            continue
        stack.append((node, True))
        if node.right is not None:
            stack.append((node.right, False))
        if node.left is not None:
            stack.append((node.left, False))
```

All four patterns take `O(n)` traversal time. DFS, inorder, and postorder
stacks use `O(h)` space; BFS uses `O(w)`. A consumer that stores results, heights,
or a parent map must add that storage to the bound.

## 3. Pattern: DFS with a stack

A stack is **last in, first out**. Add the right child before the left child when you want to process the left child first.

```text
top is on the right
stack: [8] -> pop 8 -> push 10, 3 -> [10, 3] -> pop 3
```

<a id="q59"></a>
### Problem 1: Preorder traversal (easy)

**Goal:** Return a list of node values in **root, left, right** order.

**Examples:** The shared tree returns `[8, 3, 1, 6, 10, 14]`; an empty tree returns `[]`.

**Your steps:**
1. Decide what to return for an empty tree.
2. Start a stack with the root and an empty result list.
3. Remove a node, record its value, and arrange its children so the left is processed first.
4. Continue until the stack is empty. Test a root with only a right child.

<details>
<summary>Hint 1: stack order</summary>

The last child pushed will be popped first. Which child should you push first?

</details>

<details>
<summary>Hint 2: missing children</summary>

Only push a child if it exists. That way every item removed from the stack is a node.

</details>

<details>
<summary>Show solution: preorder traversal</summary>

```python
def preorder(root):
    if root is None:
        return []

    result = []
    stack = [root]
    while stack:
        node = stack.pop()
        result.append(node.value)
        # LIFO: push right first so left is processed first.
        if node.right is not None:
            stack.append(node.right)
        if node.left is not None:
            stack.append(node.left)
    return result
```

**Complexity:** `O(n)` time, `O(h)` auxiliary stack space, and `O(n)` for the returned list.

</details>

**Variation:** Return the values in root, right, left order. Which two lines change?

**Interview explanation:** "I visit the node before its children and push right
before left because the stack processes the most recent item first."

<a id="q60"></a>
### Problem 2: Maximum depth (easy)

**Goal:** Return the maximum number of nodes on a root-to-leaf path.

**Examples:** Empty tree -> `0`; one node -> `1`; shared tree -> `3`.

**Your steps:**
1. Handle the empty tree.
2. Put the root and its depth on a stack.
3. Process each node, update the deepest depth seen, and add existing children with their depths.
4. Return the deepest value. Test a chain and a tree with a deeper right side.

<details>
<summary>Hint 1: carry extra information</summary>

Each stack item can hold both the node and its depth.

</details>

<details>
<summary>Hint 2: children</summary>

If the current node has depth `d`, its children have depth `d + 1`.

</details>

<details>
<summary>Show solution: maximum depth</summary>

```python
def max_depth(root):
    if root is None:
        return 0

    deepest = 0
    stack = [(root, 1)]
    while stack:
        node, depth = stack.pop()
        deepest = max(deepest, depth)
        # Carry each child's depth alongside the node.
        if node.right is not None:
            stack.append((node.right, depth + 1))
        if node.left is not None:
            stack.append((node.left, depth + 1))
    return deepest
```

**Complexity:** `O(n)` time and `O(h)` auxiliary stack space, with `O(n)` worst-case space.

</details>

**Variation:** Count the leaves using the same stack pattern. A leaf has neither child.

**Interview explanation:** "Each stack entry carries its own depth, and I keep
the largest depth seen rather than mixing state from different branches."

<a id="q61"></a>
### Problem 3: Path sum (easy)

**Goal:** Return `True` if a root-to-leaf path adds up to `target`. A path must end at a leaf.

**Examples:** For the shared tree, target `12` is `True` (`8 + 3 + 1`); target `11` is `False` because `8 + 3` does not end at a leaf. An empty tree returns `False`.

**Your steps:**
1. Put the root and its value on the stack.
2. Pop a node and the sum of the path ending at that node.
3. If it is a leaf, compare the sum with the target.
4. Otherwise, add each child and its updated path sum to the stack.

<details>
<summary>Hint 1: what belongs to each path?</summary>

Different branches have different sums, so store the sum with each node.

</details>

<details>
<summary>Hint 2: when should a match count?</summary>

A matching sum at an internal node is not enough: check that both children are missing.

</details>

<details>
<summary>Show solution: path sum</summary>

```python
def has_path_sum(root, target):
    if root is None:
        return False

    stack = [(root, root.value)]
    while stack:
        node, path_sum = stack.pop()
        if node.left is None and node.right is None and path_sum == target:
            return True
        if node.right is not None:
            stack.append((node.right, path_sum + node.right.value))
        if node.left is not None:
            stack.append((node.left, path_sum + node.left.value))
    return False
```

**Complexity:** `O(n)` time and `O(h)` auxiliary stack space. Negative values are allowed, so do not stop just because a partial sum is greater than the target.

</details>

**Variation:** Return the number of root-to-leaf paths whose sum equals the target.

**Interview explanation:** "I carry each path's sum and only accept a match at a
leaf, because the problem requires a complete root-to-leaf path."

## 4. Pattern: BFS with a queue

**Breadth-first search (BFS)** explores one level at a time. A queue is **first in, first out**. Python's `collections.deque` supports efficient removal from the front with `popleft()`.

```text
queue starts: [8]
take 8, add its children: [3, 10]
take 3, add its children: [10, 1, 6]
```

<a id="q62"></a>
### Problem 4: Level-order traversal (medium)

**Goal:** Return a separate list of values for each level, from top to bottom and left to right.

**Examples:** The shared tree returns `[[8], [3, 10], [1, 6, 14]]`; an empty tree returns `[]`.

**Your steps:**
1. Handle the empty tree and start a queue containing the root.
2. Record how many nodes are in the queue at the start of the level.
3. Remove exactly that many nodes; add their values to one level.
4. Add their children to the queue for the next level.

<details>
<summary>Hint 1: where does one level end?</summary>

Save `len(queue)` before processing that level. Children added during the loop belong to the next level.

</details>

<details>
<summary>Hint 2: which child comes first?</summary>

Add the left child before the right child to preserve left-to-right order.

</details>

<details>
<summary>Show solution: level order</summary>

```python
from collections import deque


def level_order(root):
    if root is None:
        return []

    levels = []
    queue = deque([root])
    while queue:
        level = []
        level_size = len(queue)
        for _ in range(level_size):
            node = queue.popleft()
            level.append(node.value)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)
        levels.append(level)
    return levels
```

**Complexity:** `O(n)` time, `O(w)` auxiliary queue space, and `O(n)` for the returned levels. The queue may contain nodes from two adjacent levels, but its size remains `O(w)`.

</details>

**Variation:** Return only the rightmost value from each level.

**Interview explanation:** "I freeze the queue size at each level's start so
children added during processing belong to the next output group."

<a id="q63"></a>
### Problem 5: Minimum depth (easy)

**Goal:** Return the number of nodes on the shortest root-to-leaf path.

**Examples:** Empty tree -> `0`; one node -> `1`; shared tree -> `3`.

**Your steps:**
1. Start a queue with the root and depth `1`.
2. Remove nodes in BFS order.
3. Return the depth as soon as a leaf is removed.
4. Add existing children with depth plus one.

<details>
<summary>Hint 1: why can we stop early?</summary>

BFS visits all nodes at depth `d` before any node at depth `d + 1`.

</details>

<details>
<summary>Hint 2: what is a leaf?</summary>

A node with only one child is not a leaf. Both children must be missing.

</details>

<details>
<summary>Show solution: minimum depth</summary>

```python
from collections import deque


def min_depth(root):
    if root is None:
        return 0

    queue = deque([(root, 1)])
    while queue:
        node, depth = queue.popleft()
        if node.left is None and node.right is None:
            return depth
        if node.left is not None:
            queue.append((node.left, depth + 1))
        if node.right is not None:
            queue.append((node.right, depth + 1))
```

**Complexity:** `O(n)` time in the worst case and `O(w)` auxiliary queue space.

</details>

**Variation:** Return the value of the first leaf found at the minimum depth. Decide what to return for an empty tree.

**Interview explanation:** "BFS visits depths in increasing order, so its first
leaf gives the shortest root-to-leaf path."

## 5. Pattern: iterative inorder

**Inorder** visits left subtree, node, then right subtree. For a BST with distinct values, this produces values in increasing order. For an ordinary binary tree, it does not necessarily produce sorted values.

<a id="q64"></a>
### Problem 6: Inorder traversal (easy)

**Goal:** Return all values in left, node, right order.

**Examples:** The shared tree returns `[1, 3, 6, 8, 10, 14]`; an empty tree returns `[]`.

**Your steps:**
1. Start at the root with an empty stack.
2. Push nodes while moving left until there is no left child.
3. Pop one node and record it.
4. Move to its right child and repeat until both the current node and stack are empty.

<details>
<summary>Hint 1: what does the stack remember?</summary>

It remembers ancestors whose left side is being explored but whose own value has not yet been visited.

</details>

<details>
<summary>Hint 2: when do we visit a node?</summary>

Visit it after popping it, not when first pushing it.

</details>

<details>
<summary>Show solution: inorder traversal</summary>

```python
def inorder(root):
    result = []
    stack = []
    current = root
    while current is not None or stack:
        while current is not None:
            stack.append(current)
            current = current.left
        current = stack.pop()
        result.append(current.value)
        current = current.right
    return result
```

**Complexity:** `O(n)` time, `O(h)` auxiliary stack space, and `O(n)` for the output.

</details>

**Variation:** Return values in descending order for a BST by visiting right, node, left.

**Interview explanation:** "The stack remembers ancestors while I go left;
after visiting an ancestor, I explore its right subtree."

<a id="q65"></a>
### Problem 7: Kth smallest in a BST (medium)

**Goal:** Given a BST with distinct values and a **one-based** integer `k`, return its kth smallest value. Return `None` when `k` is outside `1..n`.

**Examples:** For the shared BST, `k = 3` returns `6`; `k = 0` and `k = 7` return `None`.

**Your steps:**
1. Use the same inorder stack pattern.
2. Count nodes as they are popped.
3. Return as soon as the count reaches `k`.
4. If traversal ends first, return `None`.

<details>
<summary>Hint 1: do you need to build the entire sorted list?</summary>

No. An inorder traversal of a BST visits the smallest values first.

</details>

<details>
<summary>Hint 2: how do you handle invalid k?</summary>

Reject values below one before traversal. If the stack empties before the kth visit, there are too few nodes.

</details>

<details>
<summary>Show solution: kth smallest</summary>

```python
def kth_smallest(root, k):
    if k < 1:
        return None

    stack = []
    current = root
    visited = 0
    while current is not None or stack:
        while current is not None:
            stack.append(current)
            current = current.left
        current = stack.pop()
        visited += 1
        if visited == k:
            return current.value
        current = current.right
    return None
```

**Complexity:** `O(h + k)` time before a valid kth visit and `O(h)` auxiliary space. For invalid `k > n`, the traversal takes `O(n)` time. If this query is extremely frequent, discuss storing subtree sizes as an additional design trade-off.

</details>

**Variation:** Find the kth largest value without reversing an output list.

**Interview explanation:** "A BST's inorder traversal is sorted, so I can stop
at the kth visit without building and sorting a separate list."

## 6. Pattern: DFS with ancestor bounds

Checking only a node's immediate children is not enough to validate a BST. Every node must also obey constraints inherited from its ancestors.

```text
       8
      / \
     3   10
        /
       6    <- less than 10, but invalid: it is in 8's right subtree
```

<a id="q66"></a>
### Problem 8: Validate a BST (medium)

**Goal:** Return whether the entire tree is a valid BST with **no duplicate values**. An empty tree is valid.

**Examples:** The shared tree returns `True`; the diagram above returns `False`; a root `8` with a left child `8` returns `False`.

**Your steps:**
1. Put the root on a stack with no lower or upper limit.
2. For each node, check that its value is strictly between its limits.
3. Give the left child the current value as its upper limit.
4. Give the right child the current value as its lower limit.

<details>
<summary>Hint 1: why keep two limits?</summary>

An ancestor may constrain the node from above while a different ancestor constrains it from below.

</details>

<details>
<summary>Hint 2: do the bounds include the boundary?</summary>

No. This guide excludes duplicates, so both comparisons are strict.

</details>

<details>
<summary>Show solution: validate BST</summary>

```python
def is_valid_bst(root):
    if root is None:
        return True

    stack = [(root, None, None)]
    while stack:
        node, lower, upper = stack.pop()
        if lower is not None and node.value <= lower:
            return False
        if upper is not None and node.value >= upper:
            return False
        if node.right is not None:
            stack.append((node.right, node.value, upper))
        if node.left is not None:
            stack.append((node.left, lower, node.value))
    return True
```

**Complexity:** `O(n)` time and `O(h)` auxiliary stack space. Values must be mutually comparable, and `None` is reserved here to mean no bound.

</details>

**Variation:** Explain how the rules and comparisons would change if duplicates were allowed only in right subtrees.

**Interview explanation:** "I carry both ancestor limits because comparing
only a node's immediate children misses deeper ordering violations."

## 7. Pattern: iterative postorder

**Postorder** handles children before their parent. This matters when a parent's answer depends on the answers from its children. We can simulate the recursive call stack with `(node, visited)` markers:

1. On the first visit, push the node back marked `True`.
2. Push its children marked `False`.
3. When the marked node returns to the top, both children have already been processed.

Store computed results in a dictionary keyed by node. The shared `TreeNode` class uses object identity for dictionary keys; nodes remain distinct even if values repeat.

<a id="q67"></a>
### Problem 9: Diameter of a binary tree (medium)

**Goal:** Return the number of **edges** in the longest path between any two nodes. The path does not have to pass through the root.

**Examples:** The shared tree has diameter `4`, for example `1 -> 3 -> 8 -> 10 -> 14`. An empty tree or a single node has diameter `0`.

**Your steps:**
1. Process nodes in postorder.
2. Store each node's height in **nodes**: `1 + max(left_height, right_height)`.
3. A path through the node has `left_height + right_height` edges.
4. Keep the largest path seen anywhere.

<details>
<summary>Hint 1: what is the height of a missing child?</summary>

Use `0`. A leaf then has height `1`, and its path through itself has zero edges.

</details>

<details>
<summary>Hint 2: why do children need to come first?</summary>

You need their heights before computing the path through the parent.

</details>

<details>
<summary>Show solution: diameter</summary>

```python
def diameter(root):
    if root is None:
        return 0

    heights = {}
    longest = 0
    stack = [(root, False)]
    while stack:
        node, visited = stack.pop()
        if not visited:
            stack.append((node, True))
            if node.right is not None:
                stack.append((node.right, False))
            if node.left is not None:
                stack.append((node.left, False))
        else:
            left = heights.get(node.left, 0)
            right = heights.get(node.right, 0)
            longest = max(longest, left + right)
            heights[node] = 1 + max(left, right)
    return longest
```

**Complexity:** `O(n)` time and `O(n)` auxiliary space for stored heights. The traversal stack itself takes `O(h)` space for a binary tree.

</details>

**Variation:** Determine whether every node has left and right subtree heights differing by at most one.

**Interview explanation:** "I compute child heights before their parent, then
test the longest path through every node, not only the root."

<a id="q68"></a>
### Problem 10: Binary tree maximum path sum (hard)

**Goal:** Return the largest sum on a nonempty path between any two nodes. A path may start and end anywhere, but cannot branch into three directions. Return `None` for an empty tree.

**Examples:** For the shared tree, the maximum is `41` (`6 + 3 + 8 + 10 + 14`). A single node `-5` returns `-5`, not `0`.

**Your steps:**
1. Visit children before their parent.
2. For each child, use its best downward gain, or `0` if including it would reduce the sum.
3. Update the best overall path using the node and both useful child gains.
4. Store the node's value plus only the larger child gain for its parent.

<details>
<summary>Hint 1: why can the overall path use both children?</summary>

The path can go from one child subtree, through the node, into the other child subtree.

</details>

<details>
<summary>Hint 2: why can the parent receive only one child gain?</summary>

Going upward to the parent already uses one direction. Taking both children as well would create a branch, not a path.

</details>

<details>
<summary>Show solution: maximum path sum</summary>

```python
def max_path_sum(root):
    if root is None:
        return None

    gains = {}
    best = root.value
    stack = [(root, False)]
    while stack:
        node, visited = stack.pop()
        if not visited:
            stack.append((node, True))
            if node.right is not None:
                stack.append((node.right, False))
            if node.left is not None:
                stack.append((node.left, False))
        else:
            left = max(0, gains.get(node.left, 0))
            right = max(0, gains.get(node.right, 0))
            best = max(best, node.value + left + right)
            gains[node] = node.value + max(left, right)
    return best
```

**Complexity:** `O(n)` time and `O(n)` auxiliary space for the gains dictionary. Initializing `best` to the root's value preserves correctness for all-negative trees.

</details>

**Variation:** Return the maximum sum of a path that must start at the root and end at a leaf. How does that change the handling of negative children?

**Interview explanation:** "A completed path may use both children, but the
gain sent upward can use only one; otherwise it would branch."

## 8. Pattern: parent map

A tree node normally points down to its children, not up to its parent. Build a **parent map** when you need to travel upward. We will compare nodes by identity, not by their values, so duplicate values are safe.

<a id="q69"></a>
### Problem 11: Lowest common ancestor (medium)

**Goal:** Given a general binary tree and two node objects `p` and `q`, return their lowest common ancestor (LCA). A node can be its own ancestor. Return `None` if either target is missing or the tree is empty.

**Examples:** In the shared tree, the LCA of nodes `1` and `6` is node `3`; the LCA of nodes `3` and `6` is node `3`.

**Your steps:**
1. Traverse from the root and record each child's parent.
2. Stop once both target node objects have been found, or the tree is exhausted.
3. Walk from `p` to the root, storing its ancestors.
4. Walk upward from `q` until you reach one of those stored nodes.

<details>
<summary>Hint 1: how do you detect a missing target?</summary>

After traversal, check whether both target objects are keys in the parent map.

</details>

<details>
<summary>Hint 2: can the answer be p or q?</summary>

Yes. Include each target itself in its own ancestor path.

</details>

<details>
<summary>Show solution: lowest common ancestor</summary>

```python
def lowest_common_ancestor(root, p, q):
    if root is None or p is None or q is None:
        return None

    parent = {root: None}
    stack = [root]
    while stack and (p not in parent or q not in parent):
        node = stack.pop()
        if node.left is not None:
            parent[node.left] = node
            stack.append(node.left)
        if node.right is not None:
            parent[node.right] = node
            stack.append(node.right)

    if p not in parent or q not in parent:
        return None

    ancestors = set()
    current = p
    while current is not None:
        ancestors.add(current)
        current = parent[current]
    current = q
    while current not in ancestors:
        current = parent[current]
    return current
```

**Complexity:** `O(n)` time and `O(n)` auxiliary space in the worst case. The map uses node identity and assumes nodes are hashable, as in the shared class.

</details>

**Variation:** If the tree is guaranteed to be a BST and both nodes are present, use their values to walk from the root without building a parent map.

**Interview explanation:** "I record parent links, mark one node's ancestors,
and walk upward from the other until the paths meet."

## 9. Pattern: serialize and reconstruct with BFS

**Serialization** converts a tree into data that can be stored or sent elsewhere. **Deserialization** reconstructs the tree from that data. Here, we use a list containing integer values and `None` markers for missing children.

<a id="q70"></a>
### Problem 12: Serialize and deserialize a binary tree (hard)

**Goal:** Write iterative functions that preserve both values and tree shape. This example assumes integer node values and a valid format produced by `serialize`.

**Examples:** A root `1` with only a right child `2` serializes to `[1, None, 2, None, None]`; an empty tree serializes to `[]`.

**Your steps:**
1. For serialization, use BFS and record `None` for each missing child.
2. For deserialization, create the root from the first value.
3. Use a queue of parents; read two values for each parent, creating children when the values are not `None`.
4. Compare both values and shape after a round trip.

<details>
<summary>Hint 1: why record missing children?</summary>

Without `None` markers, a root with only a left child and a root with only a right child could produce the same list of values.

</details>

<details>
<summary>Hint 2: which nodes go into the deserialization queue?</summary>

Only real nodes. Each real parent consumes exactly two child entries in this format.

</details>

<details>
<summary>Show solution: serialize and deserialize</summary>

```python
from collections import deque


def serialize(root):
    if root is None:
        return []

    values = []
    queue = deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            values.append(None)
        else:
            values.append(node.value)
            queue.append(node.left)
            queue.append(node.right)
    return values


def deserialize(values):
    if not values:
        return None

    root = TreeNode(values[0])
    queue = deque([root])
    index = 1
    while queue:
        parent = queue.popleft()
        left_value, right_value = values[index], values[index + 1]
        index += 2
        if left_value is not None:
            parent.left = TreeNode(left_value)
            queue.append(parent.left)
        if right_value is not None:
            parent.right = TreeNode(right_value)
            queue.append(parent.right)
    return root
```

**Complexity:** Each function takes `O(n)` time and `O(w)` auxiliary queue space, excluding the `O(n)` serialized list or reconstructed tree. A nonempty proper binary tree produces `2n + 1` entries including missing-child markers. For an external API, validate the entire input format, reject malformed or extra data, and define resource limits; this exercise assumes trusted output from `serialize`.

</details>

**Variation:** Design a compact format that removes trailing `None` markers. Explain how the decoder knows when omitted children are empty, and define how it rejects malformed input.

**Interview explanation:** "Values alone don't identify a tree's shape, so my
BFS encoding includes missing-child markers and consumes them in parent order."

## 10. Putting the patterns together

| Problem | Pattern | Time | Auxiliary space |
|---|---|---:|---:|
| Preorder, maximum depth, path sum | DFS stack | `O(n)` | `O(h)` |
| Level order, minimum depth | BFS queue | `O(n)` | `O(w)` |
| Inorder traversal | Inorder stack | `O(n)` | `O(h)` |
| Kth smallest in a BST | Inorder stack | `O(h + k)` for valid `k` | `O(h)` |
| Validate BST | DFS with bounds | `O(n)` | `O(h)` |
| Diameter, maximum path sum | Postorder with results | `O(n)` | `O(n)` |
| Lowest common ancestor | Parent map | `O(n)` | `O(n)` |
| Serialize and deserialize | BFS queue | `O(n)` | `O(w)` |

These are worst-case bounds except where explicitly noted; output lists use extra space. The tree is assumed to have no cycles or shared child nodes.

### One request, two ways to trace a tree

```mermaid
sequenceDiagram
    participant Learner
    participant Stack as DFS stack
    participant Queue as BFS queue
    Learner->>Stack: Push root 8
    Stack-->>Learner: Pop 8, then push 10 and 3
    Stack-->>Learner: Pop 3 next: explore one branch
    Learner->>Queue: Enqueue root 8
    Queue-->>Learner: Dequeue 8, then enqueue 3 and 10
    Queue-->>Learner: Dequeue 3, then 10: explore this level
```

## 11. Debugging practice

Try explaining the bug before reading the answer.

1. **A level-order solution uses `for _ in range(len(queue))` but recomputes the loop boundary while adding children.** What could happen?
2. **A BST validator checks only whether `left.value < node.value < right.value`.** Which tree from this guide breaks it?
3. **A maximum path sum solution starts its answer at `0`.** What happens for a single node with value `-5`?
4. **A minimum-depth solution returns when it sees a missing child.** What happens when the root has only one child?

<details>
<summary>Show debugging answers</summary>

1. Capture the number of nodes at the beginning of each level; otherwise the boundary can change and mix levels. In Python specifically, `range(len(queue))` is evaluated once when the `for` loop starts, so that exact expression is safe. A `while` loop that repeatedly checks a changing `len(queue)` needs extra care.
2. The bounds diagram has `6` as a descendant in `8`'s right subtree. It is less than `10` but violates the ancestor bound set by `8`.
3. It returns `0` incorrectly even though a path must contain a node. Initialize the best result to an actual node value.
4. The root is not a leaf. Continue through the existing child until a node with no children is reached.

</details>

## 12. Interview questions and answers

1. **When do you choose BFS instead of DFS?**  
   **Interview-ready answer:** "I choose BFS when I need levels or the shortest path by edge count in an unweighted tree. I choose DFS when exploring a path or computing subtree information is more natural."  
   **Example:** Minimum depth can stop at the first leaf removed from a BFS queue.  
   **Senior follow-up:** Compare `O(w)` queue space with `O(h)` stack space; neither is always smaller.

2. **Why is an inorder traversal sorted only for a BST?**  
   **Interview-ready answer:** "The BST property puts all smaller values in the left subtree and all larger values in the right subtree. Visiting left, node, right therefore gives increasing values."  
   **Example:** The shared BST yields `1, 3, 6, 8, 10, 14`.  
   **Senior follow-up:** Define a duplicate policy before claiming the order is strictly increasing.

3. **Why can't I validate a BST by checking immediate children only?**  
   **Interview-ready answer:** "A descendant must also obey the limits imposed by all its ancestors. I carry a valid lower and upper bound down the tree."  
   **Example:** A `6` under the right subtree of `8` is invalid, even if it is the left child of `10`.  
   **Senior follow-up:** Explain inclusive versus exclusive bounds if the interviewer allows duplicates.

4. **Why does diameter need postorder?**  
   **Interview-ready answer:** "The path through a node depends on the heights of both children, so I calculate those heights before processing their parent."  
   **Example:** At root `8`, both child heights are `2`, giving a path of `4` edges through it.  
   **Senior follow-up:** A diameter might lie entirely inside a subtree, so keep a best value across all nodes.

5. **How do you avoid recursion limits on a skewed tree?**  
   **Interview-ready answer:** "I can replace recursive calls with an explicit stack or queue, keeping the traversal state myself."  
   **Example:** A chain of thousands of nodes may exceed Python's recursion limit, while an iterative loop can continue if memory permits.  
   **Senior follow-up:** An explicit stack still uses memory; it avoids call-stack limits, not the underlying space requirement.

6. **How do you handle repeated node values in LCA?**  
   **Interview-ready answer:** "I track node objects, not just their values, because two different nodes may contain the same value."  
   **Example:** Two separate nodes with value `3` should not be treated as the same target.  
   **Senior follow-up:** Confirm whether the problem supplies node references or values and whether values are unique.

## 13. Practice checklist

- [ ] Explain DFS, BFS, and inorder without looking.
- [ ] Trace the stack or queue on the shared tree.
- [ ] Solve each problem with the hints closed, then check the solution.
- [ ] Test empty, one-node, left-only, right-only, and skewed trees.
- [ ] Test duplicates where allowed, negative values, and missing targets.
- [ ] State whether depth or diameter counts nodes or edges.
- [ ] Explain time, auxiliary space, and output space separately.
- [ ] Revisit maximum path sum and LCA after a break.
