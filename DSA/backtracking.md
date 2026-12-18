# Iterative backtracking

[Back to the DSA index](README.md)

Explore choices without recursion. Each code fence runs in document order; inputs use finite lists and strings.

## Pattern: explicit choice stack

**Invariant:** Each stack entry represents one complete partial choice; extending it creates independent paths. Copying paths makes ownership simple but uses extra space.

```text
start []
      / \
   [1]  []
    |    |
 [1,2]  [2]
```

```mermaid
flowchart TD
    A[Push empty path] --> Q{Stack has work?}
    Q -->|yes| B[Pop a partial path]
    Q -->|no| F[Return results]
    B --> C{Complete?}
    C -->|yes| D[Record answer]
    C -->|no| E[Push valid extensions]
    D --> Q
    E --> Q
```

```python
def pattern_binary_choices(n):
    if n < 0:
        raise ValueError("n must be nonnegative")
    stack = [[]]
    result = []
    while stack:
        path = stack.pop()
        if len(path) == n:
            result.append(path)
        else:
            stack.append(path + [1])
            stack.append(path + [0])
    return result

assert pattern_binary_choices(2) == [[0, 0], [0, 1], [1, 0], [1, 1]]
```

| Pattern | Applies to exact IDs |
|---|---|
| Explicit choice stack | Q90, Q91, Q92 |
| Grid DFS with undo | Q93 |

## Pattern: grid DFS with undo

**Invariant:** The visited set contains exactly the cells on the current stack path; undo each cell when its frame finishes. This avoids mutating the grid.

```python
def pattern_grid_path_exists(grid, start, length):
    # Find any simple orthogonal path of exactly length cells from start.
    if not grid or not grid[0]:
        return False
    rows, cols = len(grid), len(grid[0])
    if any(len(row) != cols for row in grid):
        raise ValueError("grid must be rectangular")
    if length < 1:
        raise ValueError("length must be positive")
    r, c = start
    if not (0 <= r < rows and 0 <= c < cols):
        raise ValueError("start out of bounds")
    visited = {start}
    stack = [(r, c, 0)]
    directions = ((1, 0), (-1, 0), (0, 1), (0, -1))
    while stack:
        if len(stack) == length:
            return True
        r, c, direction = stack[-1]
        if direction == 4:
            stack.pop()
            visited.remove((r, c))
            continue
        stack[-1] = (r, c, direction + 1)
        dr, dc = directions[direction]
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in visited:
            visited.add((nr, nc))
            stack.append((nr, nc, 0))
    return False

assert pattern_grid_path_exists([[1, 2]], (0, 0), 2)
assert not pattern_grid_path_exists([[1, 2]], (0, 0), 3)
```

Unlike ordinary reachability, this pattern removes a cell when backtracking
so another candidate path may use it. Q93 adds a required-character check
before extending the path.

<a id="q90"></a>
### Q90. Subsets (medium)

**Goal:** Return every subset of distinct values as lists, in any order. Values must be distinct and hashable; duplicates raise `ValueError`. Empty input has one subset, `[]`.

**Example:** `[1, 2]` -> `[[], [1], [2], [1, 2]]` in any order.

**Pattern:** [Explicit choice stack](#pattern-explicit-choice-stack)

**Try it:**
1. Start at index zero with an empty path.
2. Push both the skip and take choices for each index.
3. Record paths when no indices remain.

<details>
<summary>Hint 1</summary>
Each input value has two choices: included or excluded.
</details>

<details>
<summary>Hint 2</summary>
Store `(index, path)` on the stack and copy when including a value.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def subsets(nums):
    if len(set(nums)) != len(nums):
        raise ValueError("values must be distinct")
    stack = [(0, [])]
    result = []
    while stack:
        index, path = stack.pop()
        if index == len(nums):
            result.append(path)
        else:
            stack.append((index + 1, path))
            stack.append((index + 1, path + [nums[index]]))
    return result
```

```python
assert {tuple(x) for x in subsets([1, 2])} == {(), (1,), (2,), (1, 2)}
assert subsets([]) == [[]]
```
</details>

**Complexity:** `O(n * 2^n + 1)` time and output space; up to `O(n^2)` auxiliary stack/path space, due to copies of paths at different depths.

**Edge cases:** Empty input returns `[[]]`; duplicates raise `ValueError`.

**Interview explanation:** I explore include and exclude branches with a stack; each finished path is one subset.

**Variation:** Generate unique subsets when input values can repeat.

<a id="q91"></a>
### Q91. Permutations (distinct values) (medium)

**Goal:** Return all permutations of distinct hashable values in any order; duplicate values raise `ValueError`.

**Example:** `[1, 2]` -> `[[1, 2], [2, 1]]` in any order.

**Pattern:** [Explicit choice stack](#pattern-explicit-choice-stack)

**Try it:**
1. Start with an empty path and all values remaining.
2. For each remaining value, push a path choosing it and a shortened remainder.
3. Record paths with no remaining values.

<details>
<summary>Hint 1</summary>
A permutation chooses each input index exactly once.
</details>

<details>
<summary>Hint 2</summary>
Copy the path and the remaining list for each stack entry.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def permutations_distinct(nums):
    if len(set(nums)) != len(nums):
        raise ValueError("values must be distinct")
    stack = [([], list(nums))]
    result = []
    while stack:
        path, remaining = stack.pop()
        if not remaining:
            result.append(path)
        for i, value in enumerate(remaining):
            stack.append((path + [value], remaining[:i] + remaining[i+1:]))
    return result
```

```python
assert {tuple(x) for x in permutations_distinct([1, 2])} == {(1, 2), (2, 1)}
assert permutations_distinct([]) == [[]]
```
</details>

**Complexity:** `O(n * n! + 1)` time and output space; up to `O(n^3)` auxiliary stack/path space because `O(n^2)` pending entries can each hold `O(n)` copied elements.

**Edge cases:** Empty input returns `[[]]`; duplicates raise `ValueError`.

**Interview explanation:** I choose one remaining value at each level, and the explicit stack replaces recursive calls.

**Variation:** Produce unique permutations when duplicates are allowed.

<a id="q92"></a>
### Q92. Combination sum (distinct positive candidates unlimited reuse) (medium)

**Goal:** Return combinations summing to nonnegative integer `target`, using each distinct positive integer candidate any number of times. Order within combinations is nondecreasing. Invalid target, duplicate or nonpositive/noninteger candidates raise `ValueError`.

**Example:** `[2, 3, 6, 7]`, target `7` -> `[[2, 2, 3], [7]]` in any order.

**Pattern:** [Explicit choice stack](#pattern-explicit-choice-stack)

**Try it:**
1. Sort candidates without changing the input.
2. Keep `(start index, remaining target, path)` on a stack.
3. Reuse an index or choose a later one; record paths at zero.

<details>
<summary>Hint 1</summary>
Never return to an earlier index; that prevents rearrangements of the same combination.
</details>

<details>
<summary>Hint 2</summary>
Strictly positive candidates ensure remaining target decreases on every extension.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def combination_sum(candidates, target):
    if not isinstance(target, int) or isinstance(target, bool) or target < 0:
        raise ValueError("target must be a nonnegative integer")
    if any(not isinstance(x, int) or isinstance(x, bool) or x <= 0 for x in candidates):
        raise ValueError("candidates must be positive integers")
    if len(set(candidates)) != len(candidates):
        raise ValueError("candidates must be distinct")
    values = sorted(candidates)
    result = []
    stack = [(0, target, [])]
    while stack:
        start, remaining, path = stack.pop()
        if remaining == 0:
            result.append(path)
            continue
        for i in range(start, len(values)):
            if values[i] > remaining:
                break
            stack.append((i, remaining - values[i], path + [values[i]]))
    return result
```

```python
assert {tuple(x) for x in combination_sum([2, 3, 6, 7], 7)} == {(2, 2, 3), (7,)}
assert combination_sum([], 0) == [[]]
```
</details>

**Complexity:** Let `m` be candidate count, `d = target/min(candidates)` rounded down (zero if empty), and `S` the number of partial search paths. `O(m log m + S*(m+d) + 1)` time includes scans and path copies. Auxiliary stack and copied paths use `O(m*(d+1)^2 + m)` space; output costs `O(S*(d+1))` additionally. The search can be exponential.

**Edge cases:** Target zero returns `[[]]`; no candidates with positive target returns `[]`; invalid candidates or target raise `ValueError`.

**Interview explanation:** I maintain nondecreasing candidate indices and subtract a positive value on each step, so combinations are unique and the search terminates.

**Variation:** Allow each candidate at most once.

<a id="q93"></a>
### Q93. Word search (grid restore/nonmutate contract) (medium)

**Goal:** Return whether `word` can be formed by horizontally or vertically adjacent cells without reusing a cell. The rectangular grid of single-character strings is never mutated. Empty word is always found, even in an empty grid. Ragged grids or invalid cells raise `ValueError` before searching.

**Example:** `[['A','B'], ['C','D']]`, `"ABD"` -> `True`.

**Pattern:** [Grid DFS with undo](#pattern-grid-dfs-with-undo)

**Try it:**
1. Validate the grid and start at each matching cell.
2. Track the next direction in each stack frame and cells on the current path.
3. On exhausting a frame, remove its cell from the visited set.

<details>
<summary>Hint 1</summary>
Visited cells belong to one path, not to the entire search.
</details>

<details>
<summary>Hint 2</summary>
A frame `(row, column, word index, next direction)` simulates a recursive call and its return.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def word_search(board, word):
    cols = len(board[0]) if board else 0
    if any(len(row) != cols for row in board):
        raise ValueError("board must be rectangular")
    if any(not isinstance(cell, str) or len(cell) != 1 for row in board for cell in row):
        raise ValueError("cells must be single-character strings")
    if not isinstance(word, str):
        raise ValueError("word must be a string")
    if not word:
        return True
    rows = len(board)
    if len(word) > rows * cols:
        return False
    directions = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for r in range(rows):
        for c in range(cols):
            if board[r][c] != word[0]:
                continue
            visited = {(r, c)}
            stack = [(r, c, 0, 0)]
            while stack:
                row, col, index, direction = stack[-1]
                if index == len(word) - 1:
                    return True
                if direction == 4:
                    stack.pop()
                    visited.remove((row, col))
                    continue
                stack[-1] = (row, col, index, direction + 1)
                dr, dc = directions[direction]
                nr, nc = row + dr, col + dc
                if (0 <= nr < rows and 0 <= nc < cols and
                        (nr, nc) not in visited and board[nr][nc] == word[index + 1]):
                    visited.add((nr, nc))
                    stack.append((nr, nc, index + 1, 0))
    return False
```

```python
word_board = [['A', 'B'], ['C', 'D']]
assert word_search(word_board, 'ABD')
assert not word_search(word_board, 'ABA')
assert word_board == [['A', 'B'], ['C', 'D']]
```
</details>

**Complexity:** With `R*C` cells and word length `L>0`, `O(R*C*4*3^(L-1) + R*(C+1))` worst-case time (validation included), `O(min(L, R*C))` auxiliary space. Empty word takes `O(R*(C+1))` validation time.

**Edge cases:** Empty word is true after validation; empty grid with nonempty word is false; malformed grids raise `ValueError`. The input grid remains unchanged on success and failure.

**Interview explanation:** I simulate DFS frames and undo visited cells on backtracking, ensuring each explored path uses each cell at most once.

**Variation:** Return the coordinates of a matching path.
