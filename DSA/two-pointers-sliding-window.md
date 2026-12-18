# Two pointers and sliding windows

[Back to the DSA index](README.md)

Try each problem before opening hints. The functions below are independent, use
zero-based indices, and have unique names; run the Python blocks in order.
Inputs are not mutated unless a goal explicitly says so.

## Patterns

```text
opposite ends:   L -> [1, 2, 4, 8] <- R
window:             [left ... right] -> expand; move left to shrink
```

```mermaid
flowchart TD
    A[Ordered or contiguous input] --> B{Can boundaries move monotonically?}
    B -->|Sorted pair or inward scan| C[Opposite pointers]
    B -->|Compact in place| D[Read and write pointers]
    B -->|Contiguous range| E[Sliding window]
    E --> F{Fixed length?}
    F -->|yes| G[Fixed window]
    F -->|no| H[Expand then shrink]
```

### Opposite pointers

**Invariant:** Everything beyond either pointer has already been ruled out.
On sorted input, a sum that is too small cannot be fixed by moving the right
pointer left. This tiny example counts pairs with a target sum:

```python
def pattern_pair_exists(values, target):
    left, right = 0, len(values) - 1
    while left < right:
        total = values[left] + values[right]
        if total == target:
            return True
        if total < target:
            left += 1
        else:
            right -= 1
    return False
assert pattern_pair_exists([1, 2, 4], 6)
```

| Applicable question IDs | Why |
|---|---|
| Q23, Q24, Q25, Q26 | Compare or evaluate the two ends and eliminate an end |

### Read and write pointers

**Invariant:** The prefix before `write` already contains the desired output
in order; `read` scans the unprocessed suffix.

```python
def pattern_compact_positive(values):
    write = 0
    for value in values:
        if value > 0:
            values[write] = value
            write += 1
    return write
assert pattern_compact_positive([0, 3, 0, 2]) == 2
```

| Applicable question IDs | Why |
|---|---|
| Q27, Q28 | Compact a list without allocating another list |

### Variable sliding window

**Invariant:** Window counts or sums describe exactly the current contiguous
range; advance the left edge until its validity condition is restored.
Some problems instead shrink *while* valid to find a shortest window.

```python
def pattern_longest_at_most_sum(values, limit):
    # Nonnegative numbers make removing from the left safe.
    left = total = best = 0
    for right, value in enumerate(values):
        total += value
        while left <= right and total > limit:
            total -= values[left]
            left += 1
        best = max(best, right - left + 1)
    return best
assert pattern_longest_at_most_sum([1, 2, 1], 3) == 2
```

| Applicable question IDs | Why |
|---|---|
| Q29, Q30, Q32, Q34 | Expand and contract according to a window condition |
| Q31 | Fixed-size frequency window (also uses the fixed-window pattern) |

### Fixed sliding window

**Invariant:** Once warmed up, the running state describes exactly `k`
consecutive elements. Add the new element and remove the outgoing one.

```python
def pattern_fixed_sum(values, k):
    total = sum(values[:k])
    sums = [total]
    for right in range(k, len(values)):
        total += values[right] - values[right - k]
        sums.append(total)
    return sums
assert pattern_fixed_sum([1, 2, 3], 2) == [3, 5]
```

The snippet assumes `1 <= k <= len(values)`.

| Applicable question IDs | Why |
|---|---|
| Q31, Q33 | Compare or score windows of a known length |

## Questions

<a id="q23"></a>
### Q23. Valid palindrome (easy)

**Goal:** Return whether a string reads the same after discarding non-alphanumeric characters and applying Python's `lower()` to each retained character. Unicode alphanumeric characters are retained.

**Example:** `"A man, a plan, a canal: Panama"` -> `True`.

**Pattern:** [Opposite Pointers](#opposite-pointers)

**Try it:**
1. Put a pointer at each end.
2. Skip characters that are not alphanumeric.
3. Compare the lowercase characters, and move inward.

<details>
<summary>Hint 1</summary>

An empty filtered string is a palindrome.

</details>

<details>
<summary>Hint 2</summary>

Skip independently at both ends before comparing.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def valid_palindrome(text):
    left, right = 0, len(text) - 1
    while left < right:
        if not text[left].isalnum():
            left += 1
        elif not text[right].isalnum():
            right -= 1
        elif text[left].lower() != text[right].lower():
            return False
        else:
            left += 1
            right -= 1
    return True
```

Check the solution:

```python
assert valid_palindrome("A man, a plan, a canal: Panama")
assert valid_palindrome("!!") and not valid_palindrome("ab")
```

</details>

**Complexity:** `O(n)` time and `O(1)` auxiliary space, counting each character operation as constant.

**Edge cases:** Empty or punctuation-only text is valid; case comparison uses `lower`, not full case folding.

**Interview explanation:** I skip irrelevant characters and compare the remaining outside pair; a mismatch cannot be repaired.

**Variation:** Allow at most one deletion.

<a id="q24"></a>
### Q24. Two sum in a sorted array (easy)

**Goal:** Given a nondecreasing integer list and a target, return a tuple of two distinct zero-based indices whose values add to the target, or `None`. Any valid pair is acceptable.

**Example:** `[1, 2, 4, 7]`, target `6` -> `(1, 2)`.

**Pattern:** [Opposite Pointers](#opposite-pointers)

**Try it:**
1. Start at both ends.
2. Compare their sum to the target.
3. Move the end that can improve the sum.

<details>
<summary>Hint 1</summary>

A sum below target needs a larger value.

</details>

<details>
<summary>Hint 2</summary>

Do not reuse one index.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def two_sum_sorted(values, target):
    left, right = 0, len(values) - 1
    while left < right:
        total = values[left] + values[right]
        if total == target:
            return (left, right)
        if total < target:
            left += 1
        else:
            right -= 1
    return None
```

Check the solution:

```python
assert two_sum_sorted([1, 2, 4, 7], 6) == (1, 2)
assert two_sum_sorted([], 0) is None
assert two_sum_sorted([3, 3], 6) == (0, 1)
```

</details>

**Complexity:** `O(n)` time and `O(1)` space.

**Edge cases:** Empty and singleton lists have no pair; duplicates can form a pair.

**Interview explanation:** I eliminate one endpoint at a time because sorted order rules out every pair using it.

**Variation:** Count all index pairs, including duplicates.

<a id="q25"></a>
### Q25. Three sum (medium)

**Goal:** Return all distinct value triples summing to zero as sorted tuples, in lexicographic order. Do not mutate the input.

**Example:** `[-1, 0, 1, 2, -1, -4]` -> `[(-1, -1, 2), (-1, 0, 1)]`.

**Pattern:** [Opposite Pointers](#opposite-pointers)

**Try it:**
1. Sort a copy.
2. Fix each first value and search the remaining suffix with two pointers.
3. Skip duplicate fixed and paired values.

<details>
<summary>Hint 1</summary>

Sorted triples make duplicates easy to recognize.

</details>

<details>
<summary>Hint 2</summary>

After finding a triple, move both pointers past their current values.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def three_sum(values):
    nums = sorted(values)
    result = []
    for i in range(len(nums) - 2):
        if i and nums[i] == nums[i - 1]:
            continue
        left, right = i + 1, len(nums) - 1
        while left < right:
            total = nums[i] + nums[left] + nums[right]
            if total < 0:
                left += 1
            elif total > 0:
                right -= 1
            else:
                result.append((nums[i], nums[left], nums[right]))
                a, b = nums[left], nums[right]
                while left < right and nums[left] == a:
                    left += 1
                while left < right and nums[right] == b:
                    right -= 1
    return result
```

Check the solution:

```python
assert three_sum([-1, 0, 1, 2, -1, -4]) == [(-1, -1, 2), (-1, 0, 1)]
assert three_sum([0, 0, 0, 0]) == [(0, 0, 0)]
assert three_sum([1, 2]) == []
```

</details>

**Complexity:** `O(n^2)` time; `O(n)` for the sorted copy, excluding output.

**Edge cases:** Fewer than three values returns `[]`; repeated triples appear only once.

**Interview explanation:** I fix one value, then use sorted order to eliminate pairs and skip duplicate values.

**Variation:** Find unique triples for an arbitrary target.

<a id="q26"></a>
### Q26. Container with most water (medium)

**Goal:** Given nonnegative heights at unit-spaced positions, return the maximum area between two lines, or `0` with fewer than two lines.

**Example:** `[1, 8, 6, 2, 5, 4, 8, 3, 7]` -> `49`.

**Pattern:** [Opposite Pointers](#opposite-pointers)

**Try it:**
1. Measure the area at both ends.
2. Record the best area.
3. Move a pointer at a shorter line inward.

<details>
<summary>Hint 1</summary>

Area is width times the smaller height.

</details>

<details>
<summary>Hint 2</summary>

Keeping the shorter line while shrinking width cannot improve its current area.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def max_water(heights):
    left, right, best = 0, len(heights) - 1, 0
    while left < right:
        best = max(best, (right - left) * min(heights[left], heights[right]))
        if heights[left] <= heights[right]:
            left += 1
        else:
            right -= 1
    return best
```

Check the solution:

```python
assert max_water([1, 8, 6, 2, 5, 4, 8, 3, 7]) == 49
assert max_water([]) == 0 and max_water([2, 2]) == 2
```

</details>

**Complexity:** `O(n)` time and `O(1)` space.

**Edge cases:** Empty or singleton input returns `0`; zero heights are allowed.

**Interview explanation:** I discard a shorter boundary because any narrower container using it cannot beat the area just checked.

**Variation:** Return the indices as well as the area.

<a id="q27"></a>
### Q27. Move zeroes (easy)

**Goal:** Mutate an integer list so nonzero values keep their relative order and all zeroes follow; return the same list.

**Example:** `[0, 1, 0, 3]` -> `[1, 3, 0, 0]`.

**Pattern:** [Read And Write Pointers](#read-and-write-pointers)

**Try it:**
1. Keep a write position for the next nonzero.
2. Swap each nonzero into that position.
3. Return the original list.

<details>
<summary>Hint 1</summary>

The prefix before write contains only processed nonzero values.

</details>

<details>
<summary>Hint 2</summary>

A swap preserves the order in which nonzero values are discovered.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def move_zeroes(values):
    write = 0
    for read in range(len(values)):
        if values[read] != 0:
            values[write], values[read] = values[read], values[write]
            write += 1
    return values
```

Check the solution:

```python
sample = [0, 1, 0, 3]
assert move_zeroes(sample) is sample and sample == [1, 3, 0, 0]
assert move_zeroes([]) == []
```

</details>

**Complexity:** `O(n)` time and `O(1)` auxiliary space.

**Edge cases:** Empty, all-zero, and already compact lists work.

**Interview explanation:** I keep the nonzero prefix stable and swap each next nonzero into its next position.

**Variation:** Move a chosen value instead of zero.

<a id="q28"></a>
### Q28. Remove duplicates from sorted array (easy)

**Goal:** Mutate a nondecreasing list to place one copy of each value in its prefix; return that prefix length. Values after the prefix are unspecified.

**Example:** `[1, 1, 2]` -> length `2`, prefix `[1, 2]`.

**Pattern:** [Read And Write Pointers](#read-and-write-pointers)

**Try it:**
1. Handle the empty list.
2. Start a write index after the first value.
3. Copy each value different from the last written value.

<details>
<summary>Hint 1</summary>

Only the prefix up to the returned length matters.

</details>

<details>
<summary>Hint 2</summary>

Sorted order puts equal values together.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def remove_duplicates_sorted(values):
    if not values:
        return 0
    write = 1
    for read in range(1, len(values)):
        if values[read] != values[write - 1]:
            values[write] = values[read]
            write += 1
    return write
```

Check the solution:

```python
sample = [1, 1, 2]
size = remove_duplicates_sorted(sample)
assert size == 2 and sample[:size] == [1, 2]
assert remove_duplicates_sorted([]) == 0
```

</details>

**Complexity:** `O(n)` time and `O(1)` auxiliary space.

**Edge cases:** Empty input returns `0`; all-equal input has prefix length one.

**Interview explanation:** I write a value only when it differs from the last unique value in the prefix.

**Variation:** Allow at most two copies of each value.

<a id="q29"></a>
### Q29. Longest substring without repeating characters (medium)

```text
text:       a b b a
positions:  0 1 2 3
at right=2: second b moves left from 0 to 2 -> window "b"
at right=3: old a is behind left; keep left at 2 -> window "ba"
remember: left never moves backward
```

**Goal:** Return the length of the longest contiguous substring with no repeated Python characters.

**Example:** `"abcabcbb"` -> `3`.

**Pattern:** [Variable Sliding Window](#variable-sliding-window)

**Try it:**
1. Track the most recent index of each character.
2. Move the left edge past any repeated character in the current window.
3. Update the largest length.

<details>
<summary>Hint 1</summary>

A previous occurrence outside the window must not move left backward.

</details>

<details>
<summary>Hint 2</summary>

Use `max(left, previous + 1)`.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def longest_unique_substring(text):
    last = {}
    left = best = 0
    for right, char in enumerate(text):
        if char in last:
            left = max(left, last[char] + 1)
        last[char] = right
        best = max(best, right - left + 1)
    return best
```

Check the solution:

```python
assert longest_unique_substring("abcabcbb") == 3
assert longest_unique_substring("") == 0
assert longest_unique_substring("abba") == 2
```

</details>

**Complexity:** `O(n)` time and `O(min(n, u))` space, where `u` is the character alphabet size.

**Edge cases:** Empty text returns `0`; indices refer to Python Unicode code points.

**Interview explanation:** I keep a unique window and jump its left boundary past an in-window duplicate.

**Variation:** Return the substring, breaking ties by earliest start.

<a id="q30"></a>
### Q30. Longest repeating character replacement (medium)

**Goal:** Given a string and integer `k >= 0`, return the maximum substring length that can become one repeated character after at most `k` replacements.

**Example:** `"AABABBA"`, `k=1` -> `4`.

**Pattern:** [Variable Sliding Window](#variable-sliding-window)

**Try it:**
1. Track counts inside the window.
2. Measure the highest current count.
3. Shrink while the other characters exceed the replacement budget.

<details>
<summary>Hint 1</summary>

A window costs its length minus its most frequent count.

</details>

<details>
<summary>Hint 2</summary>

Recompute the maximum count after shrinking to maintain an exact invariant.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def character_replacement(text, k):
    counts = {}
    left = best = 0
    for right, char in enumerate(text):
        counts[char] = counts.get(char, 0) + 1
        while right - left + 1 - max(counts.values()) > k:
            old = text[left]
            counts[old] -= 1
            if counts[old] == 0:
                del counts[old]
            left += 1
        best = max(best, right - left + 1)
    return best
```

Check the solution:

```python
assert character_replacement("AABABBA", 1) == 4
assert character_replacement("", 0) == 0
assert character_replacement("AB", 0) == 1
```

</details>

**Complexity:** `O(n*u)` time and `O(u)` space, where `u` is the number of distinct characters; `O(n)` time for a fixed alphabet.

**Edge cases:** Empty string returns `0`; `k` may exceed the string length.

**Interview explanation:** I keep the window valid using its exact largest frequency, then record its length.

**Variation:** Return a longest valid window and the character to keep.

<a id="q31"></a>
### Q31. Permutation in string (medium)

**Goal:** Return whether `text` contains a contiguous permutation of `pattern`; characters are case-sensitive. The empty pattern matches.

**Example:** `pattern="ab"`, `text="eidbaooo"` -> `True`.

**Pattern:** [Fixed Sliding Window](#fixed-sliding-window)

**Try it:**
1. Count the pattern characters.
2. Maintain counts in a window of the same length.
3. Compare the frequency maps after every full window.

<details>
<summary>Hint 1</summary>

Order is irrelevant when the frequency maps match.

</details>

<details>
<summary>Hint 2</summary>

Delete zero counts when removing a character.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def contains_permutation(pattern, text):
    from collections import Counter
    size = len(pattern)
    if size == 0:
        return True
    need = Counter(pattern)
    window = Counter()
    for right, char in enumerate(text):
        window[char] += 1
        if right >= size:
            old = text[right - size]
            window[old] -= 1
            if window[old] == 0:
                del window[old]
        if right + 1 >= size and window == need:
            return True
    return False
```

Check the solution:

```python
assert contains_permutation("ab", "eidbaooo")
assert not contains_permutation("ab", "eidboaoo")
assert contains_permutation("", "")
```

</details>

**Complexity:** `O(n*u + m)` time and `O(u)` space for text length `n`, pattern length `m`, and `u` distinct characters across both inputs; comparisons can scan the maps.

**Edge cases:** Empty pattern matches; pattern longer than text cannot match.

**Interview explanation:** I compare frequency maps for each fixed-size window because equal counts characterize a permutation.

**Variation:** Return every matching start index.

<a id="q32"></a>
### Q32. Minimum size subarray sum (medium)

**Goal:** Given positive integers and a positive target, return the minimum length of a contiguous subarray with sum at least the target, or `0` if none exists.

**Example:** `target=7`, `[2, 3, 1, 2, 4, 3]` -> `2`.

**Pattern:** [Variable Sliding Window](#variable-sliding-window)

**Try it:**
1. Extend the right edge and add its value.
2. While the sum is large enough, record the length and remove the left value.
3. Return zero if no valid window was found.

<details>
<summary>Hint 1</summary>

Positive values make the sum decrease as the left edge advances.

</details>

<details>
<summary>Hint 2</summary>

Shrink repeatedly, not only once.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def min_subarray_len(target, values):
    left = total = 0
    best = len(values) + 1
    for right, value in enumerate(values):
        total += value
        while total >= target:
            best = min(best, right - left + 1)
            total -= values[left]
            left += 1
    return 0 if best > len(values) else best
```

Check the solution:

```python
assert min_subarray_len(7, [2, 3, 1, 2, 4, 3]) == 2
assert min_subarray_len(5, []) == 0
assert min_subarray_len(4, [4]) == 1
```

</details>

**Complexity:** `O(n)` time and `O(1)` space.

**Edge cases:** Empty input or insufficient total returns `0`; negative values invalidate this method.

**Interview explanation:** I expand until valid and shrink as far as possible, using positivity to safely discard shorter failed prefixes.

**Variation:** Support negative numbers with a prefix-sum monotonic deque.

<a id="q33"></a>
### Q33. Maximum average subarray (easy)

**Goal:** Return the maximum average of exactly `k` consecutive numbers. Require `1 <= k <= len(values)`; otherwise raise `ValueError`.

**Example:** `[1, 12, -5, -6, 50, 3]`, `k=4` -> `12.75`.

**Pattern:** [Fixed Sliding Window](#fixed-sliding-window)

**Try it:**
1. Sum the first window.
2. Slide by adding the incoming and subtracting the outgoing value.
3. Divide the largest sum by `k`.

<details>
<summary>Hint 1</summary>

All windows have the same denominator.

</details>

<details>
<summary>Hint 2</summary>

Initialize the best from the first window, not zero.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def max_average(values, k):
    if not 1 <= k <= len(values):
        raise ValueError("k must be between 1 and len(values)")
    total = sum(values[:k])
    best = total
    for right in range(k, len(values)):
        total += values[right] - values[right - k]
        best = max(best, total)
    return best / k
```

Check the solution:

```python
assert max_average([1, 12, -5, -6, 50, 3], 4) == 12.75
assert max_average([-4, -2], 1) == -2
try:
    max_average([], 1)
    assert False
except ValueError:
    pass
```

</details>

**Complexity:** `O(n)` time and `O(k)` space for the initial slice.

**Edge cases:** Invalid `k`, including any `k` for empty input, raises `ValueError`; negative values work.

**Interview explanation:** I update the fixed-size sum in constant time and compare sums before dividing.

**Variation:** Return the earliest maximizing start index.

<a id="q34"></a>
### Q34. Minimum window substring (hard)

**Goal:** Return the shortest substring of `text` containing every character of `target` with multiplicity; choose the earliest on ties. Return `''` if absent or target is empty. Characters are case-sensitive.

**Example:** `text="ADOBECODEBANC"`, `target="ABC"` -> `"BANC"`.

**Pattern:** [Variable Sliding Window](#variable-sliding-window)

**Try it:**
1. Count needed characters and track how many required occurrences are missing.
2. Expand until all occurrences are present.
3. Record and shrink valid windows until one requirement is missing.

<details>
<summary>Hint 1</summary>

Duplicates in the target matter.

</details>

<details>
<summary>Hint 2</summary>

A surplus character has nonpositive remaining need after adding it.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def min_window(text, target):
    from collections import Counter
    if not target:
        return ""
    need = Counter(target)
    missing = len(target)
    left = 0
    best_start, best_length = 0, len(text) + 1
    for right, char in enumerate(text):
        if need[char] > 0:
            missing -= 1
        need[char] -= 1
        while missing == 0:
            length = right - left + 1
            if length < best_length:
                best_start, best_length = left, length
            old = text[left]
            need[old] += 1
            if need[old] > 0:
                missing += 1
            left += 1
    return "" if best_length > len(text) else text[best_start:best_start + best_length]
```

Check the solution:

```python
assert min_window("ADOBECODEBANC", "ABC") == "BANC"
assert min_window("aa", "aa") == "aa"
assert min_window("abc", "") == "" and min_window("", "a") == ""
```

</details>

**Complexity:** `O(n + m)` time and `O(u)` space for text length `n`, target length `m`, and `u` distinct characters across both inputs, excluding output.

**Edge cases:** Empty target or no match returns `''`; duplicates and earliest ties are handled.

**Interview explanation:** I count missing occurrences and shrink every valid window, preserving the earliest equal-length result.

**Variation:** Return all minimum-length windows.
