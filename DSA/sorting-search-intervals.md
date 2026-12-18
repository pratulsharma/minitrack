# Sorting, searching, and intervals

[Back to the DSA index](README.md)

Try each problem before opening hints. Run the Python blocks in order; names are
unique. Inputs are unchanged unless a goal says otherwise. Intervals are pairs
`[start, end]` with `start <= end`; unless noted, they represent half-open
time ranges `[start, end)`. Zero-length ranges occupy no time.

## Patterns

```text
binary search:  ruled out | [lo ... mid ... hi] | ruled out
interval sweep: [---A---) [---B---)    touching: no time overlap
```

```mermaid
flowchart TD
    A[Choose by structure] --> B{Monotone decision?}
    B -->|yes| C[Binary search]
    B -->|no, values need rearranging| D[Partition or merge]
    B -->|no, ranges| E[Sort intervals and scan]
    E --> F{Need concurrent count?}
    F -->|yes| G[Heap of end times]
    F -->|no| H[Merge or greedy scan]
```

### Binary search

**Invariant:** For a lower bound, every index before `lo` is too small and
every index at or after `hi` is a possible answer boundary. The search range
`[lo, hi)` shrinks even for an empty list.

```python
def pattern_lower_bound(values, target):
    lo, hi = 0, len(values)
    while lo < hi:
        mid = (lo + hi) // 2
        if values[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo
assert pattern_lower_bound([1, 2, 2], 2) == 1
```

| Applicable question IDs | Why |
|---|---|
| Q35, Q36, Q37 | Find an item or insertion boundary |
| Q38, Q39, Q40 | Recover ordering from rotation or row-major indexing |
| Q41 | Search the monotone feasibility boundary |

### Partition and merge arrays

**Invariant:** Completed regions already have their final contents; only the
unprocessed region remains. Fill from the back if writing into spare capacity
would otherwise overwrite unread data.

```python
def pattern_partition_zero(values):
    write = 0
    for read in range(len(values)):
        if values[read] == 0:
            values[write], values[read] = values[read], values[write]
            write += 1
    return write
assert pattern_partition_zero([1, 0, 1]) == 1
```

| Applicable question IDs | Why |
|---|---|
| Q42, Q43 | Partition values or merge into the safe end of an array |

### Sort and scan intervals

**Invariant:** After sorting by start, all earlier intervals have been
accounted for; the current end summarizes the relevant active range. Merging
also joins touching ranges, but conflict/scheduling questions treat touching as
non-overlapping. Empty ranges are ignored as they occupy no time.

```python
def pattern_has_conflict(intervals):
    end = None
    for start, stop in sorted((a, b) for a, b in intervals if a < b):
        if end is not None and start < end:
            return True
        end = stop
    return False
assert not pattern_has_conflict([[0, 2], [2, 3]])
```

| Applicable question IDs | Why |
|---|---|
| Q44, Q45 | Coalesce overlapping or touching ranges |
| Q46, Q47 | Greedily avoid or detect time conflicts |
| Q48 | Count simultaneous ranges with a min-heap of end times |

## Questions

<a id="q35"></a>
### Q35. Binary search (easy)

**Goal:** Given a nondecreasing integer list, return the leftmost index of the target, or `-1` if absent.

**Example:** `[1, 2, 2, 4]`, target `2` -> `1`.

**Pattern:** [Binary Search](#binary-search)

**Try it:**
1. Find the first index whose value is at least the target.
2. Check whether that index exists and equals the target.

<details>
<summary>Hint 1</summary>

Use a half-open interval `[lo, hi)`.

</details>

<details>
<summary>Hint 2</summary>

Do not stop at an arbitrary duplicate.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def binary_search(values, target):
    lo, hi = 0, len(values)
    while lo < hi:
        mid = (lo + hi) // 2
        if values[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo if lo < len(values) and values[lo] == target else -1
```

Check the solution:

```python
assert binary_search([1, 2, 2, 4], 2) == 1
assert binary_search([], 1) == -1
```

</details>

**Complexity:** `O(log n)` time and `O(1)` space.

**Edge cases:** Empty list and missing target return `-1`; duplicates return the leftmost.

**Interview explanation:** I find the lower bound and verify that it actually equals the target.

**Variation:** Find the rightmost matching index.

<a id="q36"></a>
### Q36. Search insert position (easy)

**Goal:** Return the leftmost index where a target can be inserted into a nondecreasing list while preserving order.

**Example:** `[1, 3, 5, 6]`, target `2` -> `1`.

**Pattern:** [Binary Search](#binary-search)

**Try it:**
1. Search the half-open range of possible boundaries.
2. Discard positions whose value is smaller.
3. Return the remaining boundary.

<details>
<summary>Hint 1</summary>

The answer can be `len(values)`.

</details>

<details>
<summary>Hint 2</summary>

Equal values stay on the right side of the boundary.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def search_insert(values, target):
    lo, hi = 0, len(values)
    while lo < hi:
        mid = (lo + hi) // 2
        if values[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo
```

Check the solution:

```python
assert search_insert([1, 3, 5, 6], 2) == 1
assert search_insert([], 5) == 0 and search_insert([1, 1], 1) == 0
```

</details>

**Complexity:** `O(log n)` time and `O(1)` space.

**Edge cases:** Empty input returns zero; duplicates insert before existing copies.

**Interview explanation:** I locate the first value not less than the target, which is exactly its insertion boundary.

**Variation:** Insert after existing equal values.

<a id="q37"></a>
### Q37. First and last position in sorted array (medium)

**Goal:** Return `(first, last)` indices of the target in a nondecreasing list, or `(-1, -1)` if absent.

**Example:** `[1, 2, 2, 4]`, target `2` -> `(1, 2)`.

**Pattern:** [Binary Search](#binary-search)

**Try it:**
1. Find the lower bound.
2. If absent, return the sentinel pair.
3. Find the first index strictly greater than target and subtract one.

<details>
<summary>Hint 1</summary>

Use two separate binary searches.

</details>

<details>
<summary>Hint 2</summary>

The second comparison should advance past equal values.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def search_range(values, target):
    lo, hi = 0, len(values)
    while lo < hi:
        mid = (lo + hi) // 2
        if values[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    first = lo
    if first == len(values) or values[first] != target:
        return (-1, -1)
    hi = len(values)
    while lo < hi:
        mid = (lo + hi) // 2
        if values[mid] <= target:
            lo = mid + 1
        else:
            hi = mid
    return (first, lo - 1)
```

Check the solution:

```python
assert search_range([1, 2, 2, 4], 2) == (1, 2)
assert search_range([], 0) == (-1, -1)
```

</details>

**Complexity:** `O(log n)` time and `O(1)` space.

**Edge cases:** Empty or absent input gives `(-1, -1)`; one match gives equal indices.

**Interview explanation:** I find the two insertion boundaries around the target and convert the upper boundary to an inclusive index.

**Variation:** Return the number of occurrences.

<a id="q38"></a>
### Q38. Search rotated sorted array (medium)

**Goal:** Given a rotation of a strictly increasing list of distinct integers, return the target index, or `-1` if absent.

**Example:** `[4, 5, 6, 7, 0, 1, 2]`, target `0` -> `4`.

**Pattern:** [Binary Search](#binary-search)

**Try it:**
1. Examine the middle and identify which half is sorted.
2. Determine whether the target lies within that half.
3. Discard the other half.

<details>
<summary>Hint 1</summary>

At least one half is sorted.

</details>

<details>
<summary>Hint 2</summary>

Compare endpoints inclusively when deciding whether the target lies there.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def search_rotated(values, target):
    lo, hi = 0, len(values) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if values[mid] == target:
            return mid
        if values[lo] <= values[mid]:
            if values[lo] <= target < values[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        elif values[mid] < target <= values[hi]:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
```

Check the solution:

```python
assert search_rotated([4, 5, 6, 7, 0, 1, 2], 0) == 4
assert search_rotated([], 1) == -1 and search_rotated([1], 1) == 0
```

</details>

**Complexity:** `O(log n)` time and `O(1)` space.

**Edge cases:** Empty or absent returns `-1`; distinctness is required for the sorted-half test.

**Interview explanation:** I identify a sorted half and keep it only if its range can contain the target.

**Variation:** Handle duplicates and explain the possible linear worst case.

<a id="q39"></a>
### Q39. Find minimum in rotated sorted array (medium)

**Goal:** Return the minimum of a rotated strictly increasing integer list. Return `None` for empty input; values are distinct.

**Example:** `[4, 5, 1, 2, 3]` -> `1`.

**Pattern:** [Binary Search](#binary-search)

**Try it:**
1. Handle empty input.
2. Compare the middle value with the rightmost value.
3. Keep the half containing the minimum until one index remains.

<details>
<summary>Hint 1</summary>

If middle exceeds right, the minimum lies strictly to its right.

</details>

<details>
<summary>Hint 2</summary>

Otherwise middle itself could be the minimum.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def find_min_rotated(values):
    if not values:
        return None
    lo, hi = 0, len(values) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if values[mid] > values[hi]:
            lo = mid + 1
        else:
            hi = mid
    return values[lo]
```

Check the solution:

```python
assert find_min_rotated([4, 5, 1, 2, 3]) == 1
assert find_min_rotated([]) is None and find_min_rotated([3]) == 3
```

</details>

**Complexity:** `O(log n)` time and `O(1)` space.

**Edge cases:** Empty returns `None`; an unrotated or singleton list works.

**Interview explanation:** I retain the side that must contain the pivot, never discarding a possible minimum.

**Variation:** Return the pivot index.

<a id="q40"></a>
### Q40. Search a 2D matrix (medium)

**Goal:** Return whether a target appears in a rectangular matrix globally sorted in row-major order. Empty matrix or zero columns returns `False`.

**Example:** `[[1, 3, 5], [7, 9, 11]]`, target `9` -> `True`.

**Pattern:** [Binary Search](#binary-search)

**Try it:**
1. Treat the matrix as one sorted sequence.
2. Map a virtual index to row and column.
3. Binary-search the virtual sequence.

<details>
<summary>Hint 1</summary>

For `cols` columns use quotient and remainder.

</details>

<details>
<summary>Hint 2</summary>

Check emptiness before indexing row zero.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def search_matrix(matrix, target):
    if not matrix or not matrix[0]:
        return False
    cols = len(matrix[0])
    lo, hi = 0, len(matrix) * cols
    while lo < hi:
        mid = (lo + hi) // 2
        value = matrix[mid // cols][mid % cols]
        if value == target:
            return True
        if value < target:
            lo = mid + 1
        else:
            hi = mid
    return False
```

Check the solution:

```python
assert search_matrix([[1, 3, 5], [7, 9, 11]], 9)
assert not search_matrix([], 1) and not search_matrix([[]], 1)
```

</details>

**Complexity:** `O(log(rows*cols))` time and `O(1)` space.

**Edge cases:** Empty matrix or empty rows returns `False`; rectangular shape and global ordering are required.

**Interview explanation:** I binary-search a virtual flattened list without allocating it.

**Variation:** Return the row and column of the first occurrence.

<a id="q41"></a>
### Q41. Koko eating bananas (medium)

**Goal:** Piles are nonnegative integers. Each hour consumes up to `speed` from one positive pile; find minimum positive integer speed finishing within `h` hours. Require integer `h >=` the count of positive piles. With no positive piles return `0` (including empty input).

**Example:** `[3, 6, 7, 11]`, `h=8` -> `4`.

**Pattern:** [Binary Search](#binary-search)

**Try it:**
1. Handle the zero-work case.
2. Binary-search speeds from one through the largest pile.
3. Count hours with integer ceiling division and keep the feasible half.

<details>
<summary>Hint 1</summary>

Feasibility is monotone: faster speeds cannot need more hours.

</details>

<details>
<summary>Hint 2</summary>

Ceiling division is `(pile + speed - 1) // speed`.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def min_eating_speed(piles, h):
    positive = sum(pile > 0 for pile in piles)
    if h < positive:
        raise ValueError("h must cover every positive pile")
    if not positive:
        return 0
    lo, hi = 1, max(piles)
    while lo < hi:
        mid = (lo + hi) // 2
        hours = sum((pile + mid - 1) // mid for pile in piles)
        if hours <= h:
            hi = mid
        else:
            lo = mid + 1
    return lo
```

Check the solution:

```python
assert min_eating_speed([3, 6, 7, 11], 8) == 4
assert min_eating_speed([], 0) == 0 and min_eating_speed([0, 3], 1) == 3
try:
    min_eating_speed([1, 1], 1)
    assert False
except ValueError:
    pass
```

</details>

**Complexity:** `O(n log M)` time and `O(1)` auxiliary space, where `M` is the largest pile; `O(n)` for zero work.

**Edge cases:** Zero piles cost no hours; an invalid hour limit below the positive-pile count raises `ValueError`.

**Interview explanation:** I search the first feasible speed because the required hours never increase as speed increases.

**Variation:** Return the hours needed at the chosen speed.

<a id="q42"></a>
### Q42. Sort colors (medium)

**Goal:** Mutate a list containing only `0`, `1`, and `2` into nondecreasing order; return the same list.

**Example:** `[2, 0, 2, 1, 1, 0]` -> `[0, 0, 1, 1, 2, 2]`.

**Pattern:** [Partition And Merge Arrays](#partition-and-merge-arrays)

**Try it:**
1. Track the ends of the zero and two regions and scan the middle.
2. Move a zero left or a two right.
3. Only advance the scan when its current value has been handled.

<details>
<summary>Hint 1</summary>

A value swapped from the right is still unprocessed.

</details>

<details>
<summary>Hint 2</summary>

A one simply advances the scan.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def sort_colors(values):
    low = scan = 0
    high = len(values) - 1
    while scan <= high:
        if values[scan] == 0:
            values[low], values[scan] = values[scan], values[low]
            low += 1
            scan += 1
        elif values[scan] == 2:
            values[scan], values[high] = values[high], values[scan]
            high -= 1
        else:
            scan += 1
    return values
```

Check the solution:

```python
sample = [2, 0, 2, 1, 1, 0]
assert sort_colors(sample) is sample and sample == [0, 0, 1, 1, 2, 2]
assert sort_colors([]) == []
```

</details>

**Complexity:** `O(n)` time and `O(1)` auxiliary space.

**Edge cases:** Empty and single-color lists work; other values are outside the contract.

**Interview explanation:** I maintain finished zero and two regions and inspect every value in the remaining middle.

**Variation:** Sort four categories with a different strategy.

<a id="q43"></a>
### Q43. Merge two sorted arrays (easy)

**Goal:** Mutate and return `first`, which has exactly `m + n` slots: its first `m` values and all `n = len(second)` values are nondecreasing; remaining slots are placeholders. Inputs must be distinct lists.

**Example:** `first=[1, 3, 0, 0]`, `m=2`, `second=[2, 4]` -> `[1, 2, 3, 4]`.

**Pattern:** [Partition And Merge Arrays](#partition-and-merge-arrays)

**Try it:**
1. Start at the last valid value in each input.
2. Write the larger value into the last available slot.
3. Continue until every value from second is written.

<details>
<summary>Hint 1</summary>

Writing backward protects unread first-array values.

</details>

<details>
<summary>Hint 2</summary>

Any remaining first-array values are already positioned.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def merge_sorted_arrays(first, m, second):
    i, j = m - 1, len(second) - 1
    write = m + len(second) - 1
    while j >= 0:
        if i >= 0 and first[i] > second[j]:
            first[write] = first[i]
            i -= 1
        else:
            first[write] = second[j]
            j -= 1
        write -= 1
    return first
```

Check the solution:

```python
sample = [1, 3, 0, 0]
assert merge_sorted_arrays(sample, 2, [2, 4]) is sample
assert sample == [1, 2, 3, 4]
assert merge_sorted_arrays([0], 0, [1]) == [1]
```

</details>

**Complexity:** `O(m+n)` time and `O(1)` auxiliary space.

**Edge cases:** Either input may be empty; spare capacity and distinct lists are required.

**Interview explanation:** I fill from the back, so I never overwrite an unread element from the first list.

**Variation:** Merge three sorted lists into a fresh output.

<a id="q44"></a>
### Q44. Merge intervals (medium)

**Goal:** Return sorted merged intervals without mutating input. Merge overlapping or touching ranges; ignore zero-length ranges because they cover no time.

**Example:** `[[1, 3], [2, 4], [4, 5]]` -> `[[1, 5]]`.

**Pattern:** [Sort And Scan Intervals](#sort-and-scan-intervals)

**Try it:**
1. Discard empty ranges and sort a copy by start.
2. Compare each start with the end of the last result.
3. Extend that end or append a new range.

<details>
<summary>Hint 1</summary>

Touching is merged here even though touching is not a scheduling conflict.

</details>

<details>
<summary>Hint 2</summary>

Use fresh lists for the output.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def merge_intervals(intervals):
    result = []
    for start, end in sorted((a, b) for a, b in intervals if a < b):
        if result and start <= result[-1][1]:
            result[-1][1] = max(result[-1][1], end)
        else:
            result.append([start, end])
    return result
```

Check the solution:

```python
assert merge_intervals([[1, 3], [2, 4], [4, 5]]) == [[1, 5]]
assert merge_intervals([[1, 1]]) == []
```

</details>

**Complexity:** `O(n log n)` time and `O(n)` space including sorted data and output.

**Edge cases:** Empty or only zero-length intervals returns `[]`; endpoints must satisfy start <= end.

**Interview explanation:** I sort by start, then extend the current range whenever the next one overlaps or touches it.

**Variation:** Keep touching ranges separate.

<a id="q45"></a>
### Q45. Insert interval (medium)

**Goal:** Return the union after inserting one interval, without mutating input. Existing intervals may be unsorted or overlapping. Merge touching ranges and ignore zero-length ranges.

**Example:** `[[1, 2], [5, 7]]` plus `[2, 5]` -> `[[1, 7]]`.

**Pattern:** [Sort And Scan Intervals](#sort-and-scan-intervals)

**Try it:**
1. Combine the new range with the existing ranges in a fresh list.
2. Sort nonempty ranges by start.
3. Merge each range into the last output range when possible.

<details>
<summary>Hint 1</summary>

The new range may bridge several old ranges.

</details>

<details>
<summary>Hint 2</summary>

Do not change the supplied lists.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def insert_interval(intervals, new_interval):
    result = []
    combined = list(intervals) + [new_interval]
    for start, end in sorted((a, b) for a, b in combined if a < b):
        if result and start <= result[-1][1]:
            result[-1][1] = max(result[-1][1], end)
        else:
            result.append([start, end])
    return result
```

Check the solution:

```python
assert insert_interval([[1, 2], [5, 7]], [2, 5]) == [[1, 7]]
assert insert_interval([], [2, 2]) == []
```

</details>

**Complexity:** `O(n log n)` time and `O(n)` space including output.

**Edge cases:** A zero-length insertion changes nothing; intervals must satisfy start <= end.

**Interview explanation:** I sort the combined intervals and merge their union, including touching boundaries.

**Variation:** Exploit already sorted disjoint input for linear time.

<a id="q46"></a>
### Q46. Non-overlapping intervals (medium)

**Goal:** Return the minimum number of nonempty half-open intervals to remove so the rest do not overlap. Touching is allowed; empty intervals never conflict and need no removal. Do not mutate input.

**Example:** `[[1, 3], [2, 4], [3, 5]]` -> `1`.

**Pattern:** [Sort And Scan Intervals](#sort-and-scan-intervals)

**Try it:**
1. Ignore empty ranges and sort by ending time.
2. Keep the first compatible interval.
3. Count each interval that starts before the last kept end.

<details>
<summary>Hint 1</summary>

An earlier ending interval leaves at least as much room for later ones.

</details>

<details>
<summary>Hint 2</summary>

Equality at the boundary is compatible.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def erase_overlap_intervals(intervals):
    end = None
    removed = 0
    for start, stop in sorted(((a, b) for a, b in intervals if a < b), key=lambda pair: pair[1]):
        if end is not None and start < end:
            removed += 1
        else:
            end = stop
    return removed
```

Check the solution:

```python
assert erase_overlap_intervals([[1, 3], [2, 4], [3, 5]]) == 1
assert erase_overlap_intervals([[1, 1], [1, 2], [2, 3]]) == 0
```

</details>

**Complexity:** `O(n log n)` time and `O(n)` space for sorting.

**Edge cases:** Empty and zero-length intervals require no removals; start <= end is required.

**Interview explanation:** I keep the earliest finishing compatible interval, maximizing the space available for later intervals.

**Variation:** Return the intervals kept.

<a id="q47"></a>
### Q47. Meeting rooms (easy)

**Goal:** Return whether all half-open meetings can be attended by one person. Touching meetings do not conflict; zero-length meetings consume no time. Do not mutate input.

**Example:** `[[0, 5], [5, 8]]` -> `True`.

**Pattern:** [Sort And Scan Intervals](#sort-and-scan-intervals)

**Try it:**
1. Ignore empty meetings and sort by start.
2. Compare each start with the previous end.
3. Return false on a strict overlap.

<details>
<summary>Hint 1</summary>

A meeting starting exactly when another ends is compatible.

</details>

<details>
<summary>Hint 2</summary>

Once an overlap is found, the answer cannot change.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def can_attend_meetings(intervals):
    end = None
    for start, stop in sorted((a, b) for a, b in intervals if a < b):
        if end is not None and start < end:
            return False
        end = stop
    return True
```

Check the solution:

```python
assert can_attend_meetings([[0, 5], [5, 8]])
assert not can_attend_meetings([[0, 5], [4, 8]])
assert can_attend_meetings([[1, 1], [0, 2]])
```

</details>

**Complexity:** `O(n log n)` time and `O(n)` space for sorting.

**Edge cases:** Empty and zero-length meetings are compatible; start <= end is required.

**Interview explanation:** I sort by start and detect a conflict when the next meeting begins before the previous one ends.

**Variation:** Return one conflicting pair.

<a id="q48"></a>
### Q48. Meeting rooms II (medium)

**Goal:** Return the minimum rooms needed for half-open meetings. Touching meetings reuse a room; zero-length meetings need no room. Do not mutate input.

**Example:** `[[0, 30], [5, 10], [15, 20]]` -> `2`.

**Pattern:** [Sort And Scan Intervals](#sort-and-scan-intervals)

**Try it:**
1. Ignore empty meetings and sort by start.
2. Remove all ended meetings from a min-heap of end times.
3. Add the new end and record the maximum heap size.

<details>
<summary>Hint 1</summary>

The smallest end time is always at the heap top.

</details>

<details>
<summary>Hint 2</summary>

Remove ends equal to the new start as well.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def min_meeting_rooms(intervals):
    import heapq
    ends = []
    best = 0
    for start, end in sorted((a, b) for a, b in intervals if a < b):
        while ends and ends[0] <= start:
            heapq.heappop(ends)
        heapq.heappush(ends, end)
        best = max(best, len(ends))
    return best
```

Check the solution:

```python
assert min_meeting_rooms([[0, 30], [5, 10], [15, 20]]) == 2
assert min_meeting_rooms([[0, 1], [1, 2], [1, 1]]) == 1
assert min_meeting_rooms([]) == 0
```

</details>

**Complexity:** `O(n log n)` time and `O(n)` space for sorting and the heap.

**Edge cases:** No nonempty meetings needs zero rooms; start <= end is required.

**Interview explanation:** I keep end times of active meetings and reuse rooms whose meetings have ended.

**Variation:** Assign an actual room identifier to each meeting.
