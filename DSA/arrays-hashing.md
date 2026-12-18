# Arrays, Strings, Hash Maps, and Sets

[100-question roadmap](./README.md) | Next: [two pointers and windows](./two-pointers-sliding-window.md)

Start here. These are curated practice questions, not a measured popularity
ranking. Work through Q1-Q22 over several sessions. First state the goal, try the
steps, then open hints and solutions. Solutions use Python's standard library.
Run all published assertions from the repository root with:

```sh
python3 -m unittest discover -s DSA -p 'test_*guides.py'
```

## What to remember

- A **list** stores ordered items; a dictionary maps a key to a value.
- A **set** answers whether a value has been seen.
- A **frequency map** records how often each item occurs.
- A **prefix** is the part before a position; a **suffix** is the part after it.
- Dictionary/set lookup is average `O(1)`, not a worst-case guarantee.
- Unless stated otherwise, inputs are valid for the stated contract, values
  are integers, and functions return new results without mutating inputs.
- Space means auxiliary working space; returned data is identified separately.
  Python integer arithmetic is treated as constant cost for ordinary bounded
  inputs; very large integers add bit-operation costs.

## Pattern cards: recognize, remember, reuse

| Pattern | Memory phrase | Applies to |
|---|---|---|
| Seen map or set | "Ask about the past before recording today." | Q1, Q2, Q11 |
| Frequency counting | "Count, then compare or group." | Q3-Q5, Q8, Q9, Q12, Q13 |
| Two-way mapping | "One source, one destination, in both directions." | [Q14](#q14), [Q15](#q15) |
| Prefix totals | "A range is the difference of two prefixes." | Q16-Q18 |
| Independent passes and scans | "Keep the partial total or result I already know." | [Q6](#q6), [Q10](#q10), [Q19](#q19) |
| Boundary scan | "Start at a boundary; don't restart from every item." | [Q7](#q7), [Q22](#q22) |
| Read/write indices | "Read everything; write only the result." | [Q20](#q20) |
| Remember affected rows/columns | "Record decisions before applying them." | [Q21](#q21) |

### Seen map

The dictionary below remembers earlier positions. Looking up the complement
before insertion prevents using the current item twice.

```python
def pair_pattern(nums, target):
    seen = {}
    for index, value in enumerate(nums):
        needed = target - value
        if needed in seen:
            return [seen[needed], index]
        seen[value] = index
    return None
```

### Count and group

`dict.get(key, 0)` supplies zero for a key not yet counted. `Counter` is a
standard-library frequency dictionary. A tuple is immutable and usable as a key.

```python
def frequency_pattern(items):
    counts = {}
    for item in items:
        counts[item] = counts.get(item, 0) + 1
    return counts
```

### Prefix counts

`prefix[j] - prefix[i]` is the sum of indices `i` through `j - 1`. To count
target-sum ranges ending here, ask how many earlier prefixes equal
`current_prefix - target`. Keep frequencies, not just membership.

```python
def prefix_pattern(nums):
    prefix = [0]
    for value in nums:
        prefix.append(prefix[-1] + value)
    return prefix
```

```text
nums:       [ 2, -1,  3 ]
prefix:  [0,  2,  1,  4]
sum of nums[1:3] = prefix[3] - prefix[1] = 4 - 2 = 2
```

```mermaid
flowchart TD
    A[Read next value] --> B{What do I need?}
    B -->|Earlier matching value| C[Look in seen map]
    B -->|Number of occurrences| D[Update frequency map]
    B -->|Sum over a range| E[Use prefix total difference]
    C --> F[Record current state]
    D --> F
    E --> F
```

## Questions

For the specialized cards above, the linked solution is also the reusable
snippet: Q6 shows both running-product passes, Q14 shows the bidirectional
map, Q20 shows the read/write invariant, and Q21 shows detection before mutation.
Adapt the state to the question; "two passes" does not mean all these questions
share the same arithmetic.

<a id="q1"></a>
### Q1. Two sum (easy)

**Goal:** Return zero-based indices of any two distinct positions summing to
`target`; return `None` if there is no pair.

**Example:** `[2, 7, 11], 9 -> [0, 1]`.

**Pattern:** [Seen map](#seen-map).

**Try it:**
1. For each value, calculate the missing partner.
2. Check earlier values before recording this one.

<details>
<summary>Hint 1</summary>

The partner is `target - value`.

</details>
<details>
<summary>Hint 2</summary>

Store value-to-index pairs; two identical values can be a valid pair.

</details>
<details>
<summary>Solution and checks</summary>

```python
def two_sum(nums, target):
    return pair_pattern(nums, target)


assert two_sum([2, 7, 11], 9) == [0, 1]
assert two_sum([3, 3], 6) == [0, 1]
assert two_sum([3], 6) is None
```

**Complexity:** Average `O(n)` time, `O(n)` space.

</details>

**Edge cases:** Empty input, duplicates, negative numbers, no solution.

**Interview explanation:** "I check the complement among earlier values, so I
never reuse the current position."

**Variation:** Return all unique value pairs rather than indices.

<a id="q2"></a>
### Q2. Contains duplicate (easy)

**Goal:** Return whether any value occurs more than once.

**Example:** `[1, 2, 1] -> True`.

**Pattern:** [Seen map](#seen-map), using a set.

**Try it:**
1. Keep a set of earlier values.
2. Stop when a value is already present.

<details>
<summary>Hint 1</summary>

You need membership, not each value's index.

</details>
<details>
<summary>Hint 2</summary>

An empty list cannot contain a duplicate.

</details>
<details>
<summary>Solution and checks</summary>

```python
def contains_duplicate(nums):
    seen = set()
    for value in nums:
        if value in seen:
            return True
        seen.add(value)
    return False


assert contains_duplicate([1, 2, 1])
assert not contains_duplicate([])
assert not contains_duplicate([1, 2, 3])
```

**Complexity:** Average `O(n)` time, `O(n)` space.

</details>

**Edge cases:** Single value, repeated negatives, duplicates far apart.

**Interview explanation:** "A set lets me check whether I have already seen
each value without scanning the previous elements."

**Variation:** Detect duplicates within distance `k`.

<a id="q3"></a>
### Q3. Valid anagram (easy)

**Goal:** Return whether two strings contain the same characters with the same
counts. Case and whitespace are significant; no Unicode normalization is done.

**Example:** `"listen", "silent" -> True`.

**Pattern:** [Count and group](#count-and-group).

**Try it:**
1. Compare lengths.
2. Compare character frequencies.

<details>
<summary>Hint 1</summary>

Equal sets are not enough: `"aab"` and `"abb"` have the same set.

</details>
<details>
<summary>Hint 2</summary>

Python's `collections.Counter` counts each character.

</details>
<details>
<summary>Solution and checks</summary>

```python
from collections import Counter


def valid_anagram(a, b):
    return len(a) == len(b) and Counter(a) == Counter(b)


assert valid_anagram("listen", "silent")
assert not valid_anagram("aab", "abb")
assert valid_anagram("", "")
```

**Complexity:** `O(n + m)` time and `O(u)` space for `u` distinct characters.

</details>

**Edge cases:** Different lengths, repeated letters, empty strings.

**Interview explanation:** "Order doesn't matter, but multiplicity does, so I
compare frequencies rather than sorting."

**Variation:** Define case-folding and normalization for human-language input.

<a id="q4"></a>
### Q4. Group anagrams (medium)

**Goal:** Group strings with identical character counts. Any group order is valid.

**Example:** `["eat", "tea", "bat"] -> [["eat", "tea"], ["bat"]]`.

**Pattern:** [Count and group](#count-and-group).

**Try it:**
1. Create a canonical signature for each word.
2. Append the word to the group with that signature.

<details>
<summary>Hint 1</summary>

Sorting a word produces the same signature for all its anagrams.

</details>
<details>
<summary>Hint 2</summary>

Use the sorted characters as a tuple dictionary key.

</details>
<details>
<summary>Solution and checks</summary>

```python
def group_anagrams(words):
    groups = {}
    for word in words:
        key = tuple(sorted(word))
        groups.setdefault(key, []).append(word)
    return list(groups.values())


assert group_anagrams(["eat", "tea", "bat"]) == [["eat", "tea"], ["bat"]]
assert group_anagrams(["", ""]) == [["", ""]]
assert group_anagrams([]) == []
```

**Complexity:** `O(sum(L log L))` time for word lengths `L` (plus processing
empty words). Stored signatures and grouped references use `O(S + N)` space
for `S` total characters and `N` words.

</details>

**Edge cases:** Empty words, repeated words, arbitrary characters.

**Interview explanation:** "I turn each word into a stable key, then group
words sharing that key."

**Variation:** With only lowercase English letters, use a 26-count tuple.

<a id="q5"></a>
### Q5. Top k frequent elements (medium)

**Goal:** Return `k` most frequent distinct numbers, with arbitrary tie order.
Require `0 <= k <= number of distinct values`; otherwise raise `ValueError`.

**Example:** `[1, 1, 1, 2, 2, 3], 2 -> [1, 2]`.

**Pattern:** [Count and group](#count-and-group), then frequency buckets.

**Try it:**
1. Count numbers.
2. Group numbers by frequency.
3. Read buckets from highest frequency downward.

<details>
<summary>Hint 1</summary>

No frequency exceeds the input length.

</details>
<details>
<summary>Hint 2</summary>

A list indexed by frequency avoids sorting all distinct values.

</details>
<details>
<summary>Solution and checks</summary>

```python
def top_k_frequent(nums, k):
    counts = Counter(nums)
    if not 0 <= k <= len(counts):
        raise ValueError("k must be between zero and the distinct count")
    if k == 0:
        return []
    buckets = [[] for _ in range(len(nums) + 1)]
    for value, count in counts.items():
        buckets[count].append(value)
    result = []
    for count in range(len(nums), 0, -1):
        for value in buckets[count]:
            result.append(value)
            if len(result) == k:
                return result


assert top_k_frequent([1, 1, 1, 2, 2, 3], 2) == [1, 2]
assert top_k_frequent([], 0) == []
assert top_k_frequent([4], 1) == [4]
```

**Complexity:** Average `O(n)` time, `O(n)` space including buckets and output.

</details>

**Edge cases:** Ties, `k = 0`, all values identical.

**Interview explanation:** "After counting, frequency itself becomes a bounded
index, so I can gather the most common values without a full sort."

**Variation:** Compare with a size-`k` heap when `k` is small.

<a id="q6"></a>
### Q6. Product of array except self (medium)

**Goal:** Return each position's product of all other numbers without division.
For empty input return `[]`; for a singleton return `[1]`.

**Example:** `[1, 2, 3, 4] -> [24, 12, 8, 6]`.

**Pattern:** [Pattern cards](#pattern-cards-recognize-remember-reuse): independent passes.

**Try it:**
1. Store the product strictly before each position in the output.
2. Walk backward, multiplying by the product strictly after each position.

<details>
<summary>Hint 1</summary>

The empty product is `1`.

</details>
<details>
<summary>Hint 2</summary>

Update the running product after using it, so it excludes the current value.

</details>
<details>
<summary>Solution and checks</summary>

```python
def product_except_self(nums):
    result = [1] * len(nums)
    prefix = 1
    for i, value in enumerate(nums):
        result[i] = prefix
        prefix *= value
    suffix = 1
    for i in range(len(nums) - 1, -1, -1):
        result[i] *= suffix
        suffix *= nums[i]
    return result


assert product_except_self([1, 2, 3, 4]) == [24, 12, 8, 6]
assert product_except_self([0, 2, 0]) == [0, 0, 0]
assert product_except_self([5]) == [1]
```

**Complexity:** `O(n)` time and `O(1)` auxiliary space excluding output.

</details>

**Edge cases:** One zero, multiple zeroes, negative factors.

**Interview explanation:** "Everything except this position is the product
of its left side and its right side."

**Variation:** Explain why division needs special handling for zeroes.

<a id="q7"></a>
### Q7. Longest consecutive sequence (medium)

**Goal:** Return the length of the longest run of consecutive integer values,
regardless of their input positions.

**Example:** `[100, 4, 200, 1, 3, 2] -> 4`.

**Pattern:** [Pattern cards](#pattern-cards-recognize-remember-reuse): boundary scan.

**Try it:**
1. Put distinct values in a set.
2. Start counting only from values with no predecessor.

<details>
<summary>Hint 1</summary>

If `value - 1` is present, this value is not a sequence start.

</details>
<details>
<summary>Hint 2</summary>

Each distinct value belongs to one run, so scanning only starts avoids repeated work.

</details>
<details>
<summary>Solution and checks</summary>

```python
def longest_consecutive(nums):
    values = set(nums)
    longest = 0
    for value in values:
        if value - 1 not in values:
            end = value
            while end in values:
                end += 1
            longest = max(longest, end - value)
    return longest


assert longest_consecutive([100, 4, 200, 1, 3, 2]) == 4
assert longest_consecutive([1, 1, 2]) == 2
assert longest_consecutive([]) == 0
```

**Complexity:** Average `O(n)` time and `O(n)` space despite the nested loop:
each distinct value is scanned in one run.

</details>

**Edge cases:** Duplicates, negative runs, empty input.

**Interview explanation:** "I only expand from sequence starts, so I don't
recount a run from each of its members."

**Variation:** Return the actual run as well as its length.

<a id="q8"></a>
### Q8. Valid Sudoku (medium)

**Goal:** Check whether a 9-by-9 board has any repeated filled digit in a row,
column, or 3-by-3 box. Inputs contain `"1"` through `"9"` or `"."`. This checks
current constraints, not whether the puzzle is solvable.

**Example:** A row beginning with `["5", "5", ".", ...]` is invalid.

**Pattern:** [Count and group](#count-and-group), using three families of sets.

**Try it:**
1. Keep one set for each row, column, and box.
2. For each filled cell, check all three sets before inserting.

<details>
<summary>Hint 1</summary>

The box number is `(row // 3) * 3 + col // 3`.

</details>
<details>
<summary>Hint 2</summary>

Skip dots; they are not digits and may repeat.

</details>
<details>
<summary>Solution and checks</summary>

```python
def valid_sudoku(board):
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    boxes = [set() for _ in range(9)]
    for r in range(9):
        for c in range(9):
            value = board[r][c]
            if value == ".":
                continue
            box = (r // 3) * 3 + c // 3
            if value in rows[r] or value in cols[c] or value in boxes[box]:
                return False
            rows[r].add(value)
            cols[c].add(value)
            boxes[box].add(value)
    return True


board_example = [["."] * 9 for _ in range(9)]
assert valid_sudoku(board_example)
board_example[0][0] = board_example[1][1] = "5"
assert not valid_sudoku(board_example)
```

**Complexity:** `O(1)` time and space for the fixed 9-by-9 board. For a
generalized board with `b` cells, the scan and sets require `O(b)`.

</details>

**Edge cases:** Empty cells, duplicates only within a box, full valid board.

**Interview explanation:** "Each filled cell participates in three independent
uniqueness constraints, so I track all three."

**Variation:** Explain what extra search is needed to solve the puzzle.

<a id="q9"></a>
### Q9. Majority element (easy)

**Goal:** Return the value appearing more than half the time, or `None` if none exists.

**Example:** `[2, 2, 1] -> 2`; `[1, 2] -> None`.

**Pattern:** [Count and group](#count-and-group).

**Try it:**
1. Count values.
2. Find a count greater than `len(nums) // 2`.

<details>
<summary>Hint 1</summary>

"More than half" is strict, not greater than or equal to half.

</details>
<details>
<summary>Hint 2</summary>

There can be at most one strict majority.

</details>
<details>
<summary>Solution and checks</summary>

```python
def majority_element(nums):
    for value, count in Counter(nums).items():
        if count > len(nums) // 2:
            return value
    return None


assert majority_element([2, 2, 1]) == 2
assert majority_element([1, 2]) is None
assert majority_element([]) is None
```

**Complexity:** Average `O(n)` time and `O(u)` space for `u` distinct values.

</details>

**Edge cases:** No majority, singleton, empty input.

**Interview explanation:** "I explicitly verify the strict majority instead
of assuming the input guarantees one."

**Variation:** Use Boyer-Moore voting and a verification pass for `O(1)` space.

<a id="q10"></a>
### Q10. Missing number (easy)

**Goal:** Given `n` distinct numbers chosen from `0..n`, return the one missing number.

**Example:** `[3, 0, 1] -> 2`.

**Pattern:** [Pattern cards](#pattern-cards-recognize-remember-reuse): subtract known totals.

**Try it:**
1. Compute the sum of `0..n`.
2. Subtract the actual sum.

<details>
<summary>Hint 1</summary>

The expected sum is `n * (n + 1) // 2`.

</details>
<details>
<summary>Hint 2</summary>

This reasoning relies on distinct values in the promised range.

</details>
<details>
<summary>Solution and checks</summary>

```python
def missing_number(nums):
    n = len(nums)
    return n * (n + 1) // 2 - sum(nums)


assert missing_number([3, 0, 1]) == 2
assert missing_number([]) == 0
assert missing_number([0]) == 1
```

**Complexity:** `O(n)` time, `O(1)` auxiliary space under the arithmetic convention above.

</details>

**Edge cases:** Missing zero, missing `n`, empty input.

**Interview explanation:** "The promised range tells me the expected total,
so the difference isolates the missing number."

**Variation:** Use XOR to cancel matching values.

<a id="q11"></a>
### Q11. Intersection of two arrays (easy)

**Goal:** Return distinct values present in both inputs; any output order is valid.

**Example:** `[1, 2, 2], [2, 3] -> [2]`.

**Pattern:** [Seen map](#seen-map), using sets.

**Try it:**
1. Remove duplicates from each input with a set.
2. Intersect the sets.

<details>
<summary>Hint 1</summary>

Output multiplicity is not required here.

</details>
<details>
<summary>Hint 2</summary>

Set intersection uses `&` in Python.

</details>
<details>
<summary>Solution and checks</summary>

```python
def array_intersection(a, b):
    return list(set(a) & set(b))


assert set(array_intersection([1, 2, 2], [2, 3])) == {2}
assert array_intersection([], [1]) == []
```

**Complexity:** Average `O(n + m)` time, `O(n + m)` space including built sets.

</details>

**Edge cases:** No overlap, all duplicates, unequal input sizes.

**Interview explanation:** "Because only distinct shared values matter, set
intersection matches the required output directly."

**Variation:** Preserve multiplicity using minimum frequencies.

<a id="q12"></a>
### Q12. First unique character (easy)

**Goal:** Return the index of the first character appearing once, or `-1`.

**Example:** `"aabbc" -> 4`.

**Pattern:** [Count and group](#count-and-group).

**Try it:**
1. Count all characters.
2. Scan the original order to find the first count of one.

<details>
<summary>Hint 1</summary>

A character seen once so far could repeat later.

</details>
<details>
<summary>Hint 2</summary>

Use two passes to separate counting from order selection.

</details>
<details>
<summary>Solution and checks</summary>

```python
def first_unique_char(text):
    counts = Counter(text)
    for index, char in enumerate(text):
        if counts[char] == 1:
            return index
    return -1


assert first_unique_char("aabbc") == 4
assert first_unique_char("aabb") == -1
assert first_unique_char("") == -1
```

**Complexity:** `O(n)` time, `O(u)` space for distinct characters.

</details>

**Edge cases:** All repeated, first character unique, empty string.

**Interview explanation:** "I count globally, then use input order to choose
the first valid character."

**Variation:** Return the character rather than its index.

<a id="q13"></a>
### Q13. Ransom note (easy)

**Goal:** Return whether a source string has enough copies of each character
to construct the note. Each source character can be used once.

**Example:** `"aa", "aab" -> True`.

**Pattern:** [Count and group](#count-and-group).

**Try it:**
1. Count the available source characters.
2. Consume one count for each note character.

<details>
<summary>Hint 1</summary>

Check availability before decrementing.

</details>
<details>
<summary>Hint 2</summary>

Extra source characters do not invalidate the answer.

</details>
<details>
<summary>Solution and checks</summary>

```python
def can_construct(note, source):
    counts = Counter(source)
    for char in note:
        if counts[char] == 0:
            return False
        counts[char] -= 1
    return True


assert can_construct("aa", "aab")
assert not can_construct("aaa", "aab")
assert can_construct("", "")
```

**Complexity:** `O(n + m)` time, `O(u)` source-character space.

</details>

**Edge cases:** Empty note, absent characters, insufficient multiplicity.

**Interview explanation:** "This is inventory consumption: every requested
character spends one available copy."

**Variation:** Return the missing character counts.

<a id="q14"></a>
### Q14. Isomorphic strings (easy)

**Goal:** Check whether a consistent one-to-one character mapping transforms
one string into the other.

**Example:** `"egg", "add" -> True`; `"ab", "aa" -> False`.

**Pattern:** [Pattern cards](#pattern-cards-recognize-remember-reuse): two-way mapping.

**Try it:**
1. Reject different lengths.
2. Maintain both forward and reverse mappings.

<details>
<summary>Hint 1</summary>

A forward map alone might allow two source characters to map to one destination.

</details>
<details>
<summary>Hint 2</summary>

Reject any pair that contradicts an existing mapping in either direction.

</details>
<details>
<summary>Solution and checks</summary>

```python
def isomorphic(a, b):
    if len(a) != len(b):
        return False
    forward, reverse = {}, {}
    for x, y in zip(a, b):
        if x in forward and forward[x] != y:
            return False
        if y in reverse and reverse[y] != x:
            return False
        forward[x] = y
        reverse[y] = x
    return True


assert isomorphic("egg", "add")
assert not isomorphic("ab", "aa")
assert isomorphic("", "")
```

**Complexity:** `O(n)` time, `O(u)` mapping space.

</details>

**Edge cases:** Different lengths, identity mappings, repeated characters.

**Interview explanation:** "I enforce both consistency and uniqueness by
checking the mapping in both directions."

**Variation:** Apply the same rule to token sequences.

<a id="q15"></a>
### Q15. Word pattern (easy)

**Goal:** Match each pattern character one-to-one to a whitespace-separated word.

**Example:** `"abba", "dog cat cat dog" -> True`.

**Pattern:** [Pattern cards](#pattern-cards-recognize-remember-reuse): two-way mapping.

**Try it:**
1. Split the sentence on whitespace.
2. Match pattern symbols and words with two dictionaries.

<details>
<summary>Hint 1</summary>

Check token count before using `zip`, which otherwise stops at the shorter input.

</details>
<details>
<summary>Hint 2</summary>

Different pattern symbols cannot share a word.

</details>
<details>
<summary>Solution and checks</summary>

```python
def word_pattern(pattern, sentence):
    words = sentence.split()
    if len(pattern) != len(words):
        return False
    forward, reverse = {}, {}
    for symbol, word in zip(pattern, words):
        if symbol in forward and forward[symbol] != word:
            return False
        if word in reverse and reverse[word] != symbol:
            return False
        forward[symbol] = word
        reverse[word] = symbol
    return True


assert word_pattern("abba", "dog cat cat dog")
assert not word_pattern("ab", "dog dog")
assert word_pattern("", " ")
```

**Complexity:** `O(S + p)` time and `O(S + p)` space including tokenization,
where `S` is sentence length and `p` is pattern length.

</details>

**Edge cases:** Extra whitespace, no tokens, mismatched counts.

**Interview explanation:** "This is isomorphism between pattern symbols and
words rather than between two character strings."

**Variation:** Define tokenization for punctuation or quoted phrases.

<a id="q16"></a>
### Q16. Subarray sum equals k (medium)

**Goal:** Count contiguous, nonempty subarrays summing to `k`, including when
values are negative.

**Example:** `[1, 1, 1], 2 -> 2`.

**Pattern:** [Prefix counts](#prefix-counts).

**Try it:**
1. Start with one occurrence of prefix sum zero.
2. For each current prefix, count earlier prefixes differing by `k`.
3. Record the current prefix afterward.

<details>
<summary>Hint 1</summary>

The initial zero counts ranges starting at index zero.

</details>
<details>
<summary>Hint 2</summary>

Query before insertion, or `k = 0` can count an empty range.

</details>
<details>
<summary>Solution and checks</summary>

```python
def subarray_sum(nums, k):
    counts = {0: 1}
    prefix = answer = 0
    for value in nums:
        prefix += value
        answer += counts.get(prefix - k, 0)
        counts[prefix] = counts.get(prefix, 0) + 1
    return answer


assert subarray_sum([1, 1, 1], 2) == 2
assert subarray_sum([0, 0], 0) == 3
assert subarray_sum([1, -1, 0], 0) == 3
```

**Complexity:** Average `O(n)` time, `O(n)` space.

</details>

**Edge cases:** Zero target, repeated prefixes, negative numbers.

**Interview explanation:** "Each earlier prefix equal to current minus target
creates one valid ending-here subarray."

**Variation:** Return the longest such subarray using earliest prefix indices.

<a id="q17"></a>
### Q17. Range sum query, immutable (easy)

**Goal:** Preprocess numbers so inclusive range sums `left..right` are fast.
Invalid ranges raise `IndexError`. Later input mutations do not affect results.

**Example:** `[2, -1, 3]`, query `1..2 -> 2`.

**Pattern:** [Prefix counts](#prefix-counts), using stored prefix totals.

**Try it:**
1. Build a prefix array beginning with zero.
2. Subtract `prefix[left]` from `prefix[right + 1]`.

<details>
<summary>Hint 1</summary>

The extra zero avoids special-casing ranges beginning at zero.

</details>
<details>
<summary>Hint 2</summary>

Inclusive `right` becomes exclusive `right + 1` in the prefix representation.

</details>
<details>
<summary>Solution and checks</summary>

```python
class RangeSum:
    def __init__(self, nums):
        self.prefix = prefix_pattern(nums)

    def sum_range(self, left, right):
        if not 0 <= left <= right < len(self.prefix) - 1:
            raise IndexError("range must be inside the array")
        return self.prefix[right + 1] - self.prefix[left]


range_example = RangeSum([2, -1, 3])
assert range_example.sum_range(1, 2) == 2
assert range_example.sum_range(0, 0) == 2
```

**Complexity:** `O(n)` preprocessing time and space; `O(1)` per query.

</details>

**Edge cases:** Whole array, singleton range, empty input has no valid query.

**Interview explanation:** "I pay once to store cumulative totals, then answer
each immutable range query with one subtraction."

**Variation:** What structure would support frequent updates too?

<a id="q18"></a>
### Q18. Pivot index (easy)

**Goal:** Return the first index where the sum strictly to its left equals the
sum strictly to its right, or `-1`.

**Example:** `[1, 7, 3, 6, 5, 6] -> 3`.

**Pattern:** [Prefix counts](#prefix-counts).

**Try it:**
1. Compute the total.
2. Track the left sum; derive the right sum without a second array.

<details>
<summary>Hint 1</summary>

The current value belongs to neither side.

</details>
<details>
<summary>Hint 2</summary>

`right = total - left - current`.

</details>
<details>
<summary>Solution and checks</summary>

```python
def pivot_index(nums):
    total = sum(nums)
    left = 0
    for i, value in enumerate(nums):
        if left == total - left - value:
            return i
        left += value
    return -1


assert pivot_index([1, 7, 3, 6, 5, 6]) == 3
assert pivot_index([0]) == 0
assert pivot_index([]) == -1
```

**Complexity:** `O(n)` time, `O(1)` auxiliary space.

</details>

**Edge cases:** Negative values, first or last pivot, multiple pivots.

**Interview explanation:** "The total lets me derive the unvisited side while
maintaining only the sum already passed."

**Variation:** Return every pivot index.

<a id="q19"></a>
### Q19. Longest common prefix (easy)

**Goal:** Return the longest starting string shared by all words.

**Example:** `["flower", "flow", "flight"] -> "fl"`.

**Pattern:** [Pattern cards](#pattern-cards-recognize-remember-reuse): scan shared positions.

**Try it:**
1. Pick a shortest word as the maximum possible prefix.
2. Compare each position across all words.

<details>
<summary>Hint 1</summary>

The answer cannot be longer than the shortest word.

</details>
<details>
<summary>Hint 2</summary>

The first mismatch ends the prefix; later matching characters don't matter.

</details>
<details>
<summary>Solution and checks</summary>

```python
def longest_common_prefix(words):
    if not words:
        return ""
    shortest = min(words, key=len)
    for i, char in enumerate(shortest):
        if any(word[i] != char for word in words):
            return shortest[:i]
    return shortest


assert longest_common_prefix(["flower", "flow", "flight"]) == "fl"
assert longest_common_prefix(["", "abc"]) == ""
assert longest_common_prefix([]) == ""
```

**Complexity:** `O(N + N * L)` time in the worst case for `N` words and
shortest length `L`; `O(1)` working space, excluding the returned prefix.

</details>

**Edge cases:** One word, empty word, no shared first character.

**Interview explanation:** "I test aligned positions and stop at the first
disagreement because a prefix cannot skip characters."

**Variation:** Compare this with a trie if many prefix queries follow.

<a id="q20"></a>
### Q20. String compression (medium)

**Goal:** Compress runs in a mutable list of single characters in place.
Write the character and its decimal count only if count exceeds one.
Return the length of the valid compressed prefix; ignore the remaining suffix.

**Example:** `["a", "a", "b"] -> length 3, prefix ["a", "2", "b"]`.

**Pattern:** [Pattern cards](#pattern-cards-recognize-remember-reuse): read/write indices.

**Try it:**
1. Find each run's end with a read pointer.
2. Write the run character and any count digits at a write pointer.

<details>
<summary>Hint 1</summary>

Read the whole run before overwriting its beginning.

</details>
<details>
<summary>Hint 2</summary>

Counts of 10 or more need multiple character positions.

</details>
<details>
<summary>Solution and checks</summary>

```python
def compress(chars):
    read = write = 0
    while read < len(chars):
        end = read + 1
        while end < len(chars) and chars[end] == chars[read]:
            end += 1
        chars[write] = chars[read]
        write += 1
        count = end - read
        if count > 1:
            for digit in str(count):
                chars[write] = digit
                write += 1
        read = end
    return write


compressed_example = ["a"] * 12 + ["b"]
length_example = compress(compressed_example)
assert compressed_example[:length_example] == ["a", "1", "2", "b"]
assert compress([]) == 0
```

**Complexity:** `O(n)` time and `O(log n)` temporary space for decimal count
conversion in this implementation. Output occupies the original list.

</details>

**Edge cases:** Single-character runs, multi-digit counts, empty list.

**Interview explanation:** "My write pointer never gets ahead of unread data,
so I can compact runs safely in place."

**Variation:** Return a new encoded string when in-place mutation isn't required.

<a id="q21"></a>
### Q21. Set matrix zeroes (medium)

**Goal:** For each original zero in a rectangular integer matrix, set its
entire row and column to zero in place. Return `None`.

**Example:** `[[1, 0], [3, 4]]` becomes `[[0, 0], [3, 0]]`.

**Pattern:** [Pattern cards](#pattern-cards-recognize-remember-reuse): record then apply.

**Try it:**
1. Collect row and column numbers containing original zeroes.
2. Make a separate pass applying the changes.

<details>
<summary>Hint 1</summary>

Immediately zeroing a row could cause newly written zeroes to be mistaken for original ones.

</details>
<details>
<summary>Hint 2</summary>

Two sets separate detection from modification.

</details>
<details>
<summary>Solution and checks</summary>

```python
def set_zeroes(matrix):
    if not matrix or not matrix[0]:
        return
    rows, cols = set(), set()
    for r in range(len(matrix)):
        for c in range(len(matrix[0])):
            if matrix[r][c] == 0:
                rows.add(r)
                cols.add(c)
    for r in range(len(matrix)):
        for c in range(len(matrix[0])):
            if r in rows or c in cols:
                matrix[r][c] = 0


zero_example = [[1, 0], [3, 4]]
assert set_zeroes(zero_example) is None
assert zero_example == [[0, 0], [3, 0]]
assert set_zeroes([]) is None
```

**Complexity:** `O(RC)` time and `O(R + C)` auxiliary space.

</details>

**Edge cases:** Zero in first row, all zeroes, empty matrix.

**Interview explanation:** "I record which rows and columns are affected before
mutating anything, so new zeroes don't spread incorrectly."

**Variation:** Use the first row and column as markers for constant auxiliary space.

<a id="q22"></a>
### Q22. Spiral matrix (medium)

**Goal:** Return the values of a rectangular matrix in clockwise spiral order.

**Example:** `[[1, 2, 3], [4, 5, 6]] -> [1, 2, 3, 6, 5, 4]`.

**Pattern:** [Pattern cards](#pattern-cards-recognize-remember-reuse): boundary scan.

**Try it:**
1. Track top, bottom, left, and right boundaries.
2. Traverse one edge at a time and shrink its boundary.
3. Recheck boundaries before the bottom and left edges.

<details>
<summary>Hint 1</summary>

One remaining row should not be read again backward.

</details>
<details>
<summary>Hint 2</summary>

Likewise, only read the left edge if a column remains.

</details>
<details>
<summary>Solution and checks</summary>

```python
def spiral_order(matrix):
    if not matrix or not matrix[0]:
        return []
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    result = []
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            result.append(matrix[top][c])
        top += 1
        for r in range(top, bottom + 1):
            result.append(matrix[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                result.append(matrix[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                result.append(matrix[r][left])
            left += 1
    return result


assert spiral_order([[1, 2, 3], [4, 5, 6]]) == [1, 2, 3, 6, 5, 4]
assert spiral_order([[1], [2]]) == [1, 2]
assert spiral_order([]) == []
```

**Complexity:** `O(RC)` time, `O(1)` auxiliary space excluding output.

</details>

**Edge cases:** One row, one column, rectangular rather than square input.

**Interview explanation:** "Each boundary describes unvisited cells. I shrink
it after reading that edge and guard against crossing boundaries."

**Variation:** Fill an `n`-by-`n` matrix with integers in spiral order.

## Debugging and interview checkpoint

1. Explain why Q1 checks before inserting. Break that order on `[3], 6`.
2. Remove `{0: 1}` from Q16. Which ranges disappear?
3. Modify the matrix during Q21's detection pass. Why can zeroes spread too far?
4. For each dictionary-based answer, distinguish average from worst-case lookup.

**Speakable answer:** "I start by asking what state I need from earlier
elements: membership, frequency, position, or a cumulative total. That choice
often eliminates a nested scan."

**Exit checklist:** solve one problem from each pattern without opening the
solution; test its empty and duplicate cases; state mutation and complexity.
