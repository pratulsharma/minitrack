# Heaps: keep the next useful item on top

[Back to the DSA index](README.md)

Assume ordinary finite integer inputs unless a goal specifies otherwise. `k` and cooldowns are integers. Each code block can be run in order; run the shared setup first.

```python
import heapq
from collections import Counter, deque
from itertools import count

class ListNode:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next
```

## Pattern: bounded heap

**Invariant:** A min-heap of at most `k` values keeps the largest `k` seen; its root is the weakest survivor.

```text
seen: 4, 1, 7, 3     k=2
heap: [4] [1,4] [4,7] [4,7] -> root 4
```

```mermaid
flowchart LR
    A[Next item] --> B[Push into heap]
    B --> C{More than k?}
    C -->|yes| D[Pop smallest]
    C -->|no| A
    D --> A
```

```python
def pattern_largest_k(values, k):
    if k < 0:
        raise ValueError("k must be nonnegative")
    heap = []
    for value in values:
        heapq.heappush(heap, value)
        if len(heap) > k:
            heapq.heappop(heap)
    return sorted(heap)

assert pattern_largest_k([4, 1, 7, 3], 2) == [4, 7]
```

| Pattern | Applies to exact IDs |
|---|---|
| Bounded heap | Q85, Q86 |
| Heap frontier / priority scheduling | Q87 |
| Two balanced heaps | Q88 |
| Cooldown counting frame | Q89 |

## Pattern: heap frontier / priority scheduling

**Invariant:** The heap contains only currently eligible choices; the root is
the next one to process. For a merge, keep one head per nonempty stream.

```python
def pattern_merge_sorted(left, right):
    heap = []
    for source, values in enumerate((left, right)):
        if values:
            heapq.heappush(heap, (values[0], source, 0))
    result = []
    streams = (left, right)
    while heap:
        value, source, index = heapq.heappop(heap)
        result.append(value)
        index += 1
        if index < len(streams[source]):
            heapq.heappush(heap, (streams[source][index], source, index))
    return result

assert pattern_merge_sorted([1, 4], [2, 3]) == [1, 2, 3, 4]
```

## Pattern: two balanced heaps

**Memory phrase:** "Keep the middle between two roots."
All lower-half values are at most all upper-half values. Their sizes differ by
at most one, with the extra item in the lower half. Negating the lower-half
values gives a max-heap using Python's min-heap API.

```python
def pattern_stream_medians(values):
    lower, upper = [], []
    medians = []
    for value in values:
        heapq.heappush(lower, -value)
        heapq.heappush(upper, -heapq.heappop(lower))
        if len(upper) > len(lower):
            heapq.heappush(lower, -heapq.heappop(upper))
        if len(lower) > len(upper):
            medians.append(-lower[0])
        else:
            medians.append((-lower[0] + upper[0]) / 2)
    return medians

assert pattern_stream_medians([1, 2, 3]) == [1, 1.5, 2]
```

Apply to Q88. The insertion and rebalance preserve both order and size, not
just one of those properties.

## Pattern: cooldown counting frame

**Memory phrase:** "Most frequent labels force the frame; all tasks fill it."
For unit-time tasks with one shared nonnegative cooldown, a closed-form count
is simpler than simulating a heap. This pattern gives the minimum length, not
an actual schedule.

```python
def pattern_cooldown_length(tasks, cooldown):
    if not tasks:
        return 0
    counts = Counter(tasks)
    largest = max(counts.values())
    tied = sum(value == largest for value in counts.values())
    frame = (largest - 1) * (cooldown + 1) + tied
    return max(len(tasks), frame)

assert pattern_cooldown_length("AAABBB", 2) == 8
```

Apply to Q89. Task durations, dependencies, or per-task cooldowns would change
the problem; do not reuse this formula unchanged for those variants.

<a id="q85"></a>
### Q85. Kth largest element (medium)

**Goal:** Return the kth largest value counting duplicates. Require `1 <= k <= len(nums)`; otherwise raise `ValueError`. Do not mutate `nums`.

**Example:** `[3, 2, 1, 5, 6, 4]`, `k=2` -> `5`.

**Pattern:** [Bounded heap](#pattern-bounded-heap)

**Try it:**
1. Keep a min-heap of candidate values.
2. Push each value and remove the smallest if there are more than `k`.
3. Return the root after all values are seen.

<details>
<summary>Hint 1</summary>
The kth largest is the smallest among the largest k values.
</details>

<details>
<summary>Hint 2</summary>
A min-heap exposes the smallest candidate at index zero.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def kth_largest(nums, k):
    if not isinstance(k, int) or isinstance(k, bool) or not 1 <= k <= len(nums):
        raise ValueError("k must be between 1 and len(nums)")
    heap = []
    for value in nums:
        heapq.heappush(heap, value)
        if len(heap) > k:
            heapq.heappop(heap)
    return heap[0]
```

```python
assert kth_largest([3, 2, 1, 5, 6, 4], 2) == 5
assert kth_largest([2, 2], 2) == 2
```
</details>

**Complexity:** `O(n log(k+1))` time and `O(k)` auxiliary space.

**Edge cases:** One item works; empty inputs and out-of-range `k` raise `ValueError`.

**Interview explanation:** I maintain the largest `k` values seen, so the minimum survivor is the answer.

**Variation:** Return the kth smallest value instead.

<a id="q86"></a>
### Q86. K closest points to origin (medium)

**Goal:** Return the `k` closest 2D integer points, ordered by squared distance then x then y, preserving duplicates. Require `0 <= k <= len(points)` and exactly two coordinates per point; otherwise raise `ValueError`. Return tuples without mutating input.

**Example:** `[(1, 3), (-2, 2)]`, `k=1` -> `[(-2, 2)]`.

**Pattern:** [Bounded heap](#pattern-bounded-heap)

**Try it:**
1. Rank each point by squared distance and coordinates.
2. Keep the worst retained rank at the min-heap root using negated components.
3. Remove the worst when the heap exceeds `k`; sort the survivors.

<details>
<summary>Hint 1</summary>
Squared distance avoids square roots and preserves ordering.
</details>

<details>
<summary>Hint 2</summary>
Negate every component of the ranking tuple to simulate a max-heap.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def k_closest(points, k):
    if not isinstance(k, int) or isinstance(k, bool) or not 0 <= k <= len(points):
        raise ValueError("k must be between 0 and len(points)")
    heap = []
    for point in points:
        if len(point) != 2:
            raise ValueError("each point must have two coordinates")
        x, y = point
        heapq.heappush(heap, (-(x*x + y*y), -x, -y))
        if len(heap) > k:
            heapq.heappop(heap)
    ranks = sorted((-d, -x, -y) for d, x, y in heap)
    return [(x, y) for _, x, y in ranks]
```

```python
assert k_closest([(1, 3), (-2, 2)], 1) == [(-2, 2)]
assert k_closest([(1, 0), (-1, 0)], 2) == [(-1, 0), (1, 0)]
```
</details>

**Complexity:** `O(n log(k+1) + k log(k+1))` time and `O(k)` auxiliary space, including sorting the result.

**Edge cases:** `k=0` returns `[]` after validating every point; ties use coordinates; invalid `k` or point shape raises `ValueError`.

**Interview explanation:** I retain the `k` smallest distance-and-coordinate ranks and discard the largest rank first.

**Variation:** Find the k closest points to an arbitrary target.

<a id="q87"></a>
### Q87. Merge k sorted linked lists (hard)

**Goal:** Merge sorted, finite, acyclic, disjoint `ListNode` chains into a new sorted list, without mutating input nodes. `None` represents an empty list. Unsorted, cyclic or shared-node input chains raise `ValueError`.

**Example:** `1 -> 4` and `1 -> 3` produce `1 -> 1 -> 3 -> 4`.

**Pattern:** [Heap frontier / priority scheduling](#pattern-heap-frontier--priority-scheduling)

**Try it:**
1. Insert the head of each nonempty list.
2. Pop the smallest value and append a new output node.
3. Add that source node's successor until the heap is empty.

<details>
<summary>Hint 1</summary>
Only the first unseen node of each list can be its next minimum.
</details>

<details>
<summary>Hint 2</summary>
Add a unique counter to heap tuples so equal values never compare nodes.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def merge_k_lists(lists):
    heap = []
    serial = count()
    seen = set()
    for head in lists:
        node = head
        while node is not None:
            if node in seen:
                raise ValueError("lists must be acyclic and disjoint")
            seen.add(node)
            if node.next is not None and node.value > node.next.value:
                raise ValueError("lists must be sorted")
            node = node.next
        if head is not None:
            heap.append((head.value, next(serial), head))
    heapq.heapify(heap)
    dummy = ListNode(0)
    tail = dummy
    while heap:
        value, _, node = heapq.heappop(heap)
        tail.next = ListNode(value)
        tail = tail.next
        if node.next is not None:
            node = node.next
            heapq.heappush(heap, (node.value, next(serial), node))
    return dummy.next
```

```python
merged_example = merge_k_lists([ListNode(1, ListNode(4)), ListNode(1, ListNode(3))])
merged_values = []
while merged_example is not None:
    merged_values.append(merged_example.value)
    merged_example = merged_example.next
assert merged_values == [1, 1, 3, 4]
assert merge_k_lists([]) is None
```
</details>

**Complexity:** With `N` total nodes and `k` list heads, `O(k + N log(k+1))` time, `O(N + k)` auxiliary space for validation and heap, plus `O(N)` new output nodes.

**Edge cases:** Empty input or only `None` returns `None`; equal values are safe. Unsorted, cyclic and shared-node inputs raise `ValueError`.

**Interview explanation:** I keep one frontier node per list, so the smallest frontier is the next global value.

**Variation:** Reuse nodes if mutation is permitted and lists are disjoint.

<a id="q88"></a>
### Q88. Find median from data stream (hard)

```text
seen values: 1, 2, 3, 4
lower half: [1, 2] | [3, 4] :upper half
              max=2  min=3
median = (2 + 3) / 2 = 2.5
lower stores negated values internally; the diagram shows logical values
```

**Goal:** Implement `MedianFinder.add_num(value)` and `find_median()`. An empty stream raises `ValueError`; the median of an even count is the arithmetic mean.

**Example:** Add `1`, `2`, `3`: medians are `1`, `1.5`, `2`.

**Pattern:** [Two balanced heaps](#pattern-two-balanced-heaps)

**Try it:**
1. Store the lower half in a max-heap (negated values).
2. Store the upper half in a min-heap.
3. Rebalance so the lower half has the same size or one extra.

<details>
<summary>Hint 1</summary>
The median lies at the boundary between two sorted halves.
</details>

<details>
<summary>Hint 2</summary>
Move the largest lower value to the upper heap before rebalancing sizes.
</details>

<details>
<summary>Complete Python solution</summary>

```python
class MedianFinder:
    def __init__(self):
        self.lower = []
        self.upper = []

    def add_num(self, value):
        heapq.heappush(self.lower, -value)
        heapq.heappush(self.upper, -heapq.heappop(self.lower))
        if len(self.upper) > len(self.lower):
            heapq.heappush(self.lower, -heapq.heappop(self.upper))

    def find_median(self):
        if not self.lower:
            raise ValueError("median of empty stream")
        if len(self.lower) > len(self.upper):
            return -self.lower[0]
        return (-self.lower[0] + self.upper[0]) / 2
```

```python
median_example = MedianFinder()
for item in [1, 2, 3]:
    median_example.add_num(item)
assert median_example.find_median() == 2
```
</details>

**Complexity:** Each insertion is `O(log n)` time, median lookup `O(1)`, and total storage `O(n)`.

**Edge cases:** Empty lookup raises `ValueError`; duplicate and negative numbers work.

**Interview explanation:** I balance two ordered halves so their roots reveal the middle value or pair.

**Variation:** Support removing values using lazy deletion.

<a id="q89"></a>
### Q89. Task scheduler (cooldown) (medium)

**Goal:** Return the minimum unit intervals to execute all hashable task labels, with at least `cooldown` intervals between equal labels. Require nonnegative integer cooldown; invalid cooldown raises `ValueError`. Idle intervals count.

**Example:** `['A','A','A','B','B','B']`, cooldown `2` -> `8`.

**Pattern:** [Cooldown counting frame](#pattern-cooldown-counting-frame)

**Try it:**
1. Count task frequencies and find the maximum `m`.
2. Form `m-1` gaps of cooldown plus one task slot.
3. Account for all labels tied for maximum and for schedules with no idle slots.

<details>
<summary>Hint 1</summary>
Most frequent tasks force the minimum separation.
</details>

<details>
<summary>Hint 2</summary>
The frame length is `(m-1)*(cooldown+1) + number_of_maximum_labels`.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def least_interval(tasks, cooldown):
    if not isinstance(cooldown, int) or isinstance(cooldown, bool) or cooldown < 0:
        raise ValueError("cooldown must be a nonnegative integer")
    if not tasks:
        return 0
    frequencies = Counter(tasks)
    maximum = max(frequencies.values())
    tied = sum(value == maximum for value in frequencies.values())
    return max(len(tasks), (maximum - 1) * (cooldown + 1) + tied)
```

```python
assert least_interval(['A', 'A', 'A', 'B', 'B', 'B'], 2) == 8
assert least_interval([], 4) == 0
```
</details>

**Complexity:** `O(n)` time and `O(u)` space for `n` tasks and `u` distinct labels.

**Edge cases:** Empty tasks need zero intervals; zero cooldown gives `len(tasks)`; negative or noninteger cooldown raises `ValueError`.

**Interview explanation:** I use the most frequent tasks to derive a lower-bound frame and take the larger of that frame and the task count.

**Variation:** Construct an actual minimum-length schedule, including idle slots.
