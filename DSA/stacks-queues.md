# Stacks and queues: iterative interview patterns

[Back to the DSA index](README.md)

A stack removes the newest item; a queue removes the oldest. Try each problem before opening hints. Run the shared setup first, then any individual solution and its assertions. All snippets also run in order in one namespace.

```python
from collections import deque
```

```text
stack: bottom [ A, B, C ] top -> pop C
queue: front  [ A, B, C ] back -> remove A
```

```mermaid
flowchart TD
  A[Read next item] --> B{What must be remembered?}
  B -->|Unmatched or unresolved| C[Stack]
  B -->|Oldest eligible item| D[Queue]
  B -->|Extremes in a moving window| E[Monotonic deque]
```

## Pattern: Stack state

**Invariant:** The stack contains exactly the unresolved items, in the order needed to resolve the newest first. For brackets, each opener waits for its closer.

```python
def stack_pattern(items):
    pending = []
    for item in items:
        if item == '(':
            pending.append(item)
        elif item == ')':
            if not pending:
                return False
            pending.pop()
    return not pending

assert stack_pattern('(())')
```

| Questions | Why it applies |
|---|---|
| Q49, Q50, Q51, Q54 | Store unmatched delimiters, minima, operands, or path components. |
| Q55, Q56 | Rearrange stack/queue ordering. |

## Pattern: Monotonic candidates

**Invariant:** Candidates are ordered by value; remove a candidate only when a newer item makes it useless. Indices let us check distance and expiry.

```python
def increasing_index_pattern(values):
    candidates = []
    for i, value in enumerate(values):
        while candidates and values[candidates[-1]] > value:
            candidates.pop()
        candidates.append(i)
    return candidates

assert increasing_index_pattern([3, 1, 2]) == [1, 2]
```

| Questions | Why it applies |
|---|---|
| Q52, Q53 | Resolve elements waiting for a greater value. |
| Q57 | Maintain decreasing candidates inside a window. |

## Pattern: FIFO and amortized movement

**Invariant:** Items leave from the oldest eligible end; an item moved or removed once cannot incur that work again. This gives amortized constant work per item, even if one operation is expensive.

```python
def fifo_pattern(values):
    pending = deque(values)
    result = []
    while pending:
        result.append(pending.popleft())
    return result

assert fifo_pattern([1, 2]) == [1, 2]
```

| Questions | Why it applies |
|---|---|
| Q55, Q56 | Translate between FIFO and LIFO. |
| Q57, Q58 | Discard expired indices or timestamps from the front. |

<a id="q49"></a>
### Q49. Valid parentheses (easy)

**Goal:** Return whether a string containing only `()[]{}` is correctly nested; the empty string is valid.

**Example:** `'([])'` -> `True`; `'([)]'` -> `False`.

**Pattern:** [See the pattern](#pattern-stack-state).

**Try it:**
1. Push opening characters.
2. Match each closer to the top.
3. Reject a mismatch and check the stack is empty.

<details>
<summary>Hint 1</summary>

The most recent opener must close first.

</details>

<details>
<summary>Hint 2</summary>

Map each closer to its required opener.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def valid_parentheses(s):
    pairs = {')': '(', ']': '[', '}': '{'}
    stack = []
    for char in s:
        if char in '([{':
            stack.append(char)
        elif char not in pairs or not stack or stack.pop() != pairs[char]:
            return False
    return not stack
```

```python
assert valid_parentheses('([])')
assert not valid_parentheses('([)]')
assert valid_parentheses('')
```

</details>

**Complexity:** O(n) time and O(n) space.

**Edge cases:** Empty input, unmatched closers, and unfinished openers. Other characters return `False`.

**Interview explanation:** I keep unmatched openers in order, so only the top can match the next closer.

**Variation:** Return the index of the first invalid closer.

<a id="q50"></a>
### Q50. Min stack (medium)

**Goal:** Implement `push`, `pop`, `top`, and `get_min`; `pop` returns the removed value. Empty reads/removals raise `IndexError`.

**Example:** Push 3, 1, 1; after one pop the minimum is still 1.

**Pattern:** [See the pattern](#pattern-stack-state).

**Try it:**
1. Store each value with the minimum so far.
2. Update the minimum at each push.
3. Read or remove the last pair.

<details>
<summary>Hint 1</summary>

A minimum must survive duplicate values.

</details>

<details>
<summary>Hint 2</summary>

Store a minimum alongside each element.

</details>

<details>
<summary>Complete Python solution</summary>

```python
class MinStack:
    def __init__(self):
        self.items = []

    def push(self, value):
        minimum = min(value, self.items[-1][1]) if self.items else value
        self.items.append((value, minimum))

    def pop(self):
        return self.items.pop()[0]

    def top(self):
        return self.items[-1][0]

    def get_min(self):
        return self.items[-1][1]
```

```python
ms = MinStack()
for x in [3, 1, 1]:
    ms.push(x)
assert ms.pop() == 1 and ms.get_min() == 1 and ms.top() == 1
```

</details>

**Complexity:** O(1) per operation; O(n) space.

**Edge cases:** Duplicate minima, negative values, and empty stack operations.

**Interview explanation:** I record the minimum at each depth, so popping restores the previous minimum automatically.

**Variation:** Also support the maximum in constant time.

<a id="q51"></a>
### Q51. Evaluate reverse Polish notation (medium)

**Goal:** Evaluate valid postfix tokens with integer operands and `+ - * /`; division truncates toward zero without float conversion. Division by zero raises `ZeroDivisionError`.

**Example:** `["4", "-3", "/"]` -> `-1`.

**Pattern:** [See the pattern](#pattern-stack-state).

**Try it:**
1. Push integer operands.
2. For an operator pop right then left.
3. Compute and push the result.

<details>
<summary>Hint 1</summary>

Order matters for subtraction and division.

</details>

<details>
<summary>Hint 2</summary>

Divide absolute values, then restore the sign.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def eval_rpn(tokens):
    stack = []
    for token in tokens:
        if token not in {'+', '-', '*', '/'}:
            stack.append(int(token))
            continue
        right = stack.pop()
        left = stack.pop()
        if token == '+':
            result = left + right
        elif token == '-':
            result = left - right
        elif token == '*':
            result = left * right
        else:
            result = abs(left) // abs(right)
            if (left < 0) != (right < 0):
                result = -result
        stack.append(result)
    return stack[-1]
```

```python
assert eval_rpn(['4', '-3', '/']) == -1
assert eval_rpn([str(10**400), '3', '/']) == 10**400 // 3
assert eval_rpn(['2', '1', '+', '3', '*']) == 9
```

</details>

**Complexity:** O(n) stack operations and O(n) space for n tokens, excluding arbitrary-precision integer arithmetic.

**Edge cases:** Negative division, huge integers, one operand, and zero divisor. Tokens are assumed valid.

**Interview explanation:** I push operands and combine the last two in left-to-right order, restoring the sign after integer division.

**Variation:** Add an exponent operator with an explicit integer-domain contract.

<a id="q52"></a>
### Q52. Daily temperatures (medium)

**Goal:** For each temperature, return the number of days until a strictly warmer temperature, or 0.

**Example:** `[73, 74, 73, 75]` -> `[1, 2, 1, 0]`.

**Pattern:** [See the pattern](#pattern-monotonic-candidates).

**Try it:**
1. Keep indices waiting for warmth.
2. Resolve cooler days when a warmer day arrives.
3. Leave unresolved answers as zero.

<details>
<summary>Hint 1</summary>

Equal temperatures do not resolve a day.

</details>

<details>
<summary>Hint 2</summary>

Store indices so their difference gives the wait.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def daily_temperatures(temperatures):
    answer = [0] * len(temperatures)
    pending = []
    for i, temperature in enumerate(temperatures):
        while pending and temperatures[pending[-1]] < temperature:
            previous = pending.pop()
            answer[previous] = i - previous
        pending.append(i)
    return answer
```

```python
assert daily_temperatures([73, 74, 73, 75]) == [1, 2, 1, 0]
assert daily_temperatures([5, 5]) == [0, 0]
assert daily_temperatures([]) == []
```

</details>

**Complexity:** O(n) time and O(n) space.

**Edge cases:** Empty input, equal values, and decreasing temperatures.

**Interview explanation:** I keep unresolved days in non-increasing temperature order and resolve each at its first warmer day.

**Variation:** Return the warmer temperature instead of the wait.

<a id="q53"></a>
### Q53. Next greater element (easy)

**Goal:** For every position, return the first strictly greater value to its right, or `None` if absent. Duplicates are independent positions.

**Example:** `[2, 1, 2, 4]` -> `[4, 2, 4, None]`.

**Pattern:** [See the pattern](#pattern-monotonic-candidates).

**Try it:**
1. Track unresolved indices.
2. Resolve smaller values as each element arrives.
3. Return None for remaining positions.

<details>
<summary>Hint 1</summary>

Equal values cannot resolve each other.

</details>

<details>
<summary>Hint 2</summary>

Store positions rather than using values as dictionary keys.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def next_greater_element(values):
    answer = [None] * len(values)
    pending = []
    for i, value in enumerate(values):
        while pending and values[pending[-1]] < value:
            answer[pending.pop()] = value
        pending.append(i)
    return answer
```

```python
assert next_greater_element([2, 1, 2, 4]) == [4, 2, 4, None]
assert next_greater_element([2, 2]) == [None, None]
assert next_greater_element([]) == []
```

</details>

**Complexity:** O(n) time and O(n) space.

**Edge cases:** Duplicates, negative values, no greater value, and empty input.

**Interview explanation:** I resolve every waiting position as soon as its first greater value appears.

**Variation:** Find the next greater element in a circular array.

<a id="q54"></a>
### Q54. Simplify Unix path (medium)

**Goal:** Normalize an absolute Unix path: collapse slashes, ignore `.` and move up for `..`, never above root. Other components are literal.

**Example:** `/a//b/../c/` -> `/a/c`.

**Pattern:** [See the pattern](#pattern-stack-state).

**Try it:**
1. Split on slash.
2. Skip empty and dot components.
3. Pop on dot-dot otherwise push.
4. Join with a leading slash.

<details>
<summary>Hint 1</summary>

The stack represents the current absolute path.

</details>

<details>
<summary>Hint 2</summary>

Popping at root should do nothing.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def simplify_path(path):
    if not path.startswith('/'):
        raise ValueError('path must be absolute')
    parts = []
    for part in path.split('/'):
        if part == '..':
            if parts:
                parts.pop()
        elif part and part != '.':
            parts.append(part)
    return '/' + '/'.join(parts)
```

```python
assert simplify_path('/a//b/../c/') == '/a/c'
assert simplify_path('/../../') == '/'
assert simplify_path('/..././x') == '/.../x'
```

</details>

**Complexity:** O(n) time and O(n) space.

**Edge cases:** Root, repeated slashes, leading parent steps, and literal `...`. Relative paths raise `ValueError`.

**Interview explanation:** I keep the current path components on a stack and undo the last component for each parent step.

**Variation:** Resolve relative paths against a supplied working directory.

<a id="q55"></a>
### Q55. Queue using two stacks (easy)

**Goal:** Implement FIFO `push`, `pop`, and `peek`; empty pop/peek raise `IndexError`.

**Example:** Push 1 then 2; pop returns 1, peek returns 2.

**Pattern:** [See the pattern](#pattern-fifo-and-amortized-movement).

**Try it:**
1. Push new values onto an input stack.
2. When output is empty transfer all input values.
3. Pop or peek at the output top.

<details>
<summary>Hint 1</summary>

Reversing the input stack makes the oldest value accessible.

</details>

<details>
<summary>Hint 2</summary>

Only transfer when the output stack is empty.

</details>

<details>
<summary>Complete Python solution</summary>

```python
class MyQueue:
    def __init__(self):
        self.incoming = []
        self.outgoing = []

    def push(self, value):
        self.incoming.append(value)

    def _prepare(self):
        if not self.outgoing:
            while self.incoming:
                self.outgoing.append(self.incoming.pop())

    def pop(self):
        self._prepare()
        return self.outgoing.pop()

    def peek(self):
        self._prepare()
        return self.outgoing[-1]
```

```python
q = MyQueue()
q.push(1)
q.push(2)
assert q.pop() == 1 and q.peek() == 2
q.push(3)
assert [q.pop(), q.pop()] == [2, 3]
```

</details>

**Complexity:** O(1) amortized per operation, O(n) worst-case for one transfer, O(n) space.

**Edge cases:** Empty operations and pushes while older elements remain in output.

**Interview explanation:** I transfer each item at most once, preserving FIFO order with amortized constant work.

**Variation:** Add an `empty` method.

<a id="q56"></a>
### Q56. Stack using queues (easy)

**Goal:** Implement LIFO `push`, `pop`, and `top` with a FIFO queue; empty pop/top raise `IndexError`.

**Example:** Push 1 then 2; top and pop return 2.

**Pattern:** [See the pattern](#pattern-fifo-and-amortized-movement).

**Try it:**
1. Append a new value.
2. Rotate all older values behind it.
3. Remove or inspect the queue front.

<details>
<summary>Hint 1</summary>

Put the newest item at the front after every push.

</details>

<details>
<summary>Hint 2</summary>

Remember how many older items to rotate.

</details>

<details>
<summary>Complete Python solution</summary>

```python
class MyStack:
    def __init__(self):
        self.queue = deque()

    def push(self, value):
        older = len(self.queue)
        self.queue.append(value)
        for _ in range(older):
            self.queue.append(self.queue.popleft())

    def pop(self):
        return self.queue.popleft()

    def top(self):
        return self.queue[0]
```

```python
s = MyStack()
s.push(1)
s.push(2)
assert s.top() == 2 and s.pop() == 2 and s.pop() == 1
```

</details>

**Complexity:** O(n) push, O(1) pop/top, O(n) space.

**Edge cases:** One item, repeated pushes, and empty operations.

**Interview explanation:** I rotate older items behind the newest so the queue front behaves like a stack top.

**Variation:** Make push O(1) instead and shift the work to pop.

<a id="q57"></a>
### Q57. Sliding window maximum (hard)

**Goal:** Return the maximum of each contiguous window of size k; require `1 <= k <= len(values)` or raise `ValueError`.

**Example:** `[1,3,-1,-3,5,3,6,7]`, k=3 -> `[3,3,5,5,6,7]`.

**Pattern:** [See the pattern](#pattern-monotonic-candidates).

**Try it:**
1. Discard expired indices from the front.
2. Discard no-larger candidates from the back.
3. Append the index and output the front once the window is full.

<details>
<summary>Hint 1</summary>

The maximum is at the front of a decreasing deque.

</details>

<details>
<summary>Hint 2</summary>

A newer equal value outlives the older one.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def sliding_window_max(values, k):
    if not 1 <= k <= len(values):
        raise ValueError('k must fit the input')
    candidates = deque()
    answer = []
    for i, value in enumerate(values):
        while candidates and candidates[0] <= i - k:
            candidates.popleft()
        while candidates and values[candidates[-1]] <= value:
            candidates.pop()
        candidates.append(i)
        if i >= k - 1:
            answer.append(values[candidates[0]])
    return answer
```

```python
assert sliding_window_max([1, 3, -1, -3, 5, 3, 6, 7], 3) == [3, 3, 5, 5, 6, 7]
assert sliding_window_max([2, 2], 1) == [2, 2]
```

</details>

**Complexity:** O(n) time; O(k) deque space and O(n-k+1) output space.

**Edge cases:** k=1, k=n, duplicates, and invalid k.

**Interview explanation:** I discard expired and dominated indices, so the deque front is always the current maximum.

**Variation:** Return the index of each maximum with a defined tie rule.

<a id="q58"></a>
### Q58. Recent request counter (easy)

**Goal:** Implement `ping(t)` for nondecreasing integer millisecond timestamps; return the number in the inclusive interval `[t-3000, t]`, including this ping. Reject decreasing timestamps.

**Example:** Pings 1, 100, 3001, 3002 -> 1, 2, 3, 3.

**Pattern:** [See the pattern](#pattern-fifo-and-amortized-movement).

**Try it:**
1. Append the new timestamp.
2. Discard timestamps strictly below t-3000.
3. Return the queue length.

<details>
<summary>Hint 1</summary>

A timestamp exactly t-3000 is still included.

</details>

<details>
<summary>Hint 2</summary>

Monotonic input puts expired timestamps at the front.

</details>

<details>
<summary>Complete Python solution</summary>

```python
class RecentCounter:
    def __init__(self):
        self.times = deque()
        self.last = None

    def ping(self, t):
        if self.last is not None and t < self.last:
            raise ValueError('timestamps must be nondecreasing')
        self.last = t
        self.times.append(t)
        while self.times and self.times[0] < t - 3000:
            self.times.popleft()
        return len(self.times)
```

```python
counter = RecentCounter()
assert [counter.ping(t) for t in [1, 100, 3001, 3002]] == [1, 2, 3, 3]
assert counter.ping(3002) == 4
```

</details>

**Complexity:** O(1) amortized per ping, O(n) worst-case per ping and O(n) space for n retained requests.

**Edge cases:** Equal timestamps, exact 3000ms boundary, and decreasing input.

**Interview explanation:** I remove only timestamps older than the inclusive boundary; each timestamp enters and leaves once.

**Variation:** Support a configurable inclusive duration.

