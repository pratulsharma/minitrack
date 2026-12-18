# Dynamic programming and greedy decisions

[Back to the DSA index](README.md)

Inputs are finite integer sequences unless otherwise stated. Run the Python fences in document order.

```python
from bisect import bisect_left
```

## Pattern: dynamic programming

**Invariant:** Each state stores the best answer for a precisely defined smaller subproblem, computed before it is needed.

```text
stairs:  ways[0]=1 -> ways[1]=1 -> ways[2]=2 -> ways[3]=3
                         previous two determine next
```

```mermaid
flowchart LR
    A[Define state] --> B[Base cases]
    B --> C[Transition from smaller states]
    C --> D[Read final answer]
```

```python
def pattern_count_steps(n):
    # State: ways[i] counts paths to step i using jumps of one or two.
    ways = [0] * (n + 1)
    ways[0] = 1
    for i in range(1, n + 1):
        ways[i] = ways[i - 1]
        if i >= 2:
            ways[i] += ways[i - 2]
    return ways[n]

assert pattern_count_steps(3) == 3
```

The snippet assumes a nonnegative integer `n`. For each new problem, define
what a state means before changing its transition: Q95 maximizes a prefix
total, Q96 minimizes coins for an amount, and Q97 optimizes increasing
subsequence tails instead of using this counting recurrence unchanged.

| Pattern | Applies to exact IDs |
|---|---|
| Dynamic programming | Q94, Q95, Q96, Q97 |
| Greedy frontier | Q97, Q98 |

## Pattern: greedy frontier

**Invariant:** Keep the best frontier reachable so far; a dominated frontier cannot improve a later decision.

```python
def pattern_reachable_prefix(jumps):
    reach = 0
    for i, step in enumerate(jumps):
        if i > reach:
            break
        reach = max(reach, i + step)
    return reach

assert pattern_reachable_prefix([2, 0, 1]) == 3
```

<a id="q94"></a>
### Q94. Climbing stairs (easy)

**Goal:** Count ways to climb `n` stairs using steps of one or two. Require a nonnegative integer `n`, else raise `ValueError`; the empty climb has one way.

**Example:** `n=3` -> `3`.

**Pattern:** [Dynamic programming](#pattern-dynamic-programming)

**Try it:**
1. Count the empty climb and the one-step climb.
2. Each later climb ends with a one- or two-step move.
3. Keep only the previous two counts.

<details>
<summary>Hint 1</summary>
Consider where the final step started.
</details>

<details>
<summary>Hint 2</summary>
The next count is the sum of the two previous counts.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def climbing_stairs(n):
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError("n must be a nonnegative integer")
    previous, current = 1, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous
```

```python
assert climbing_stairs(3) == 3
assert climbing_stairs(0) == 1
```
</details>

**Complexity:** `O(n)` additions and `O(1)` integer variables; Python's growing integers require `O(n)` bits and `O(n^2)` bit operations overall.

**Edge cases:** Zero returns one; negative and noninteger inputs raise `ValueError`.

**Interview explanation:** I add ways ending in one and two steps while retaining only the preceding two states.

**Variation:** Count ways with steps of size one, two, or three.

<a id="q95"></a>
### Q95. House robber (medium)

**Goal:** Maximize the sum of nonadjacent house values. Values may be negative; robbing no house is allowed, so empty input returns zero.

**Example:** `[2, 7, 9, 3, 1]` -> `12`.

**Pattern:** [Dynamic programming](#pattern-dynamic-programming)

**Try it:**
1. Track the best totals for the previous two prefixes.
2. For each house choose skip or take plus the best two houses back.
3. Return the final prefix optimum.

<details>
<summary>Hint 1</summary>
Taking a house forbids taking its immediate predecessor.
</details>

<details>
<summary>Hint 2</summary>
Use `max(best_before, best_two_before + value)`.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def house_robber(nums):
    two_back = previous = 0
    for value in nums:
        two_back, previous = previous, max(previous, two_back + value)
    return previous
```

```python
assert house_robber([2, 7, 9, 3, 1]) == 12
assert house_robber([-3, -1]) == 0
```
</details>

**Complexity:** `O(n)` time and `O(1)` auxiliary space, assuming constant-cost integer arithmetic.

**Edge cases:** Empty or all-negative values return zero; a single positive house is taken.

**Interview explanation:** I compare skipping each house with taking it and combining it with the best nonadjacent prefix.

**Variation:** Houses form a circle, so first and last are adjacent.

<a id="q96"></a>
### Q96. Coin change (medium)

**Goal:** Return the minimum coins needed for a nonnegative integer amount with unlimited positive integer denominations; return `-1` when impossible. Invalid amount or coin raises `ValueError`; duplicate denominations are allowed.

**Example:** `[1, 2, 5]`, amount `11` -> `3`.

**Pattern:** [Dynamic programming](#pattern-dynamic-programming)

**Try it:**
1. Set the answer for amount zero to zero.
2. For every larger amount, try each affordable coin.
3. Add one to the best smaller reachable amount.

<details>
<summary>Hint 1</summary>
The last coin leaves a smaller amount to solve.
</details>

<details>
<summary>Hint 2</summary>
Use `amount + 1` as an unreachable sentinel.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def coin_change(coins, amount):
    if not isinstance(amount, int) or isinstance(amount, bool) or amount < 0:
        raise ValueError("amount must be a nonnegative integer")
    if any(not isinstance(coin, int) or isinstance(coin, bool) or coin <= 0 for coin in coins):
        raise ValueError("coins must be positive integers")
    dp = [0] + [amount + 1] * amount
    for total in range(1, amount + 1):
        for coin in coins:
            if coin <= total:
                dp[total] = min(dp[total], dp[total - coin] + 1)
    return dp[amount] if dp[amount] <= amount else -1
```

```python
assert coin_change([1, 2, 5], 11) == 3
assert coin_change([2], 3) == -1
```
</details>

**Complexity:** `O(amount * number_of_coins + number_of_coins)` time and `O(amount)` space.

**Edge cases:** Zero amount needs zero coins; an empty coin list cannot make a positive amount; invalid values raise `ValueError` even for zero amount.

**Interview explanation:** I solve amounts in increasing order and consider each possible last coin.

**Variation:** Count combinations instead of minimizing the number of coins.

<a id="q97"></a>
### Q97. Longest increasing subsequence (medium)

**Goal:** Return the length of a strictly increasing subsequence, not necessarily contiguous. Values are integers; equal values do not extend the sequence.

**Example:** `[10, 9, 2, 5, 3, 7, 101, 18]` -> `4`.

**Pattern:** [Greedy frontier](#pattern-greedy-frontier) with [dynamic programming](#pattern-dynamic-programming)

**Try it:**
1. Keep the smallest tail achievable for each subsequence length.
2. Binary-search the first tail at least as large as each value.
3. Replace that tail or append if none exists.

<details>
<summary>Hint 1</summary>
A smaller tail leaves at least as many future extension choices.
</details>

<details>
<summary>Hint 2</summary>
Use `bisect_left` so equal values replace rather than extend.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def longest_increasing_subsequence(nums):
    tails = []
    for value in nums:
        index = bisect_left(tails, value)
        if index == len(tails):
            tails.append(value)
        else:
            tails[index] = value
    return len(tails)
```

```python
assert longest_increasing_subsequence([10, 9, 2, 5, 3, 7, 101, 18]) == 4
assert longest_increasing_subsequence([2, 2, 2]) == 1
```
</details>

**Complexity:** `O(n log(n+1))` time and `O(n)` auxiliary space.

**Edge cases:** Empty input returns zero; repeated values do not increase length.

**Interview explanation:** I keep the smallest achievable tail per length, preserving the best chance to extend each length later.

**Variation:** Reconstruct one longest increasing subsequence with predecessor indices.

<a id="q98"></a>
### Q98. Jump game (medium)

**Goal:** Decide if the last index is reachable from index zero, where each entry is a nonnegative integer maximum jump. Empty input returns `False`; invalid entries raise `ValueError`.

**Example:** `[2, 3, 1, 1, 4]` -> `True`; `[3, 2, 1, 0, 4]` -> `False`.

**Pattern:** [Greedy frontier](#pattern-greedy-frontier)

**Try it:**
1. Start with index zero as the farthest reachable index.
2. Scan indices until one exceeds the frontier.
3. Expand the frontier by each reachable jump.

<details>
<summary>Hint 1</summary>
You need the farthest reachable position, not every route.
</details>

<details>
<summary>Hint 2</summary>
An index beyond the frontier cannot be visited to extend it.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def jump_game(nums):
    if any(not isinstance(x, int) or isinstance(x, bool) or x < 0 for x in nums):
        raise ValueError("jumps must be nonnegative integers")
    if not nums:
        return False
    reach = 0
    for index, step in enumerate(nums):
        if index > reach:
            return False
        reach = max(reach, index + step)
    return True
```

```python
assert jump_game([2, 3, 1, 1, 4])
assert not jump_game([3, 2, 1, 0, 4])
```
</details>

**Complexity:** `O(n)` time and `O(1)` auxiliary space.

**Edge cases:** Empty returns false, singleton is true even when zero, and negative or noninteger jumps raise `ValueError`.

**Interview explanation:** I extend the farthest reachable index and stop if the scan reaches an index beyond it.

**Variation:** Find the minimum number of jumps to the end.
