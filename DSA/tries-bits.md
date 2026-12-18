# Tries and bit manipulation

[Back to the DSA index](README.md)

Run Python fences in document order. Strings are case-sensitive; bit operations use Python integers.

## Pattern: trie prefix traversal

**Invariant:** After consuming a prefix, the current node represents exactly that prefix. A terminal marker distinguishes a complete word from a prefix.

```text
root -- c -- a -- t (*)
             \-- r (*)
(*) means a whole word ends here
```

```mermaid
flowchart LR
    R[root] --> C[c]
    C --> A[a]
    A --> T[t: word]
    A --> S[r: word]
```

```python
def pattern_trie_walk(root, prefix):
    # This small pattern represents child edges as nested dictionaries.
    node = root
    for char in prefix:
        if char not in node:
            return None
        node = node[char]
    return node

prefix_tree = {"c": {"a": {"t": {}, "r": {}}}}
assert pattern_trie_walk(prefix_tree, "ca") == {"t": {}, "r": {}}
assert pattern_trie_walk(prefix_tree, "do") is None
```

Q99 packages those child maps into node objects and adds a terminal flag to
distinguish a stored word from a prefix. A prefix lookup follows only its
characters; it does not scan every stored word.

| Pattern | Applies to exact IDs |
|---|---|
| Trie prefix traversal | Q99 |
| XOR cancellation | Q100 |

## Pattern: XOR cancellation

**Invariant:** After each value, the accumulator equals the XOR of all values seen; duplicate pairs cancel since `x ^ x == 0`.

```python
def pattern_xor(values):
    answer = 0
    for value in values:
        answer ^= value
    return answer

assert pattern_xor([4, 7, 4]) == 7
```

<a id="q99"></a>
### Q99. Implement trie (medium)

**Goal:** Implement `Trie.insert(word)`, `search(word)`, and `starts_with(prefix)` for strings, including the empty string. Inserting a duplicate is harmless. Non-string inputs raise `ValueError`.

**Example:** Insert `"cat"`; search `"ca"` is false and starts_with `"ca"` is true.

**Pattern:** [Trie prefix traversal](#pattern-trie-prefix-traversal)

**Try it:**
1. Give each node a character-to-child map and terminal flag.
2. Insert by creating missing nodes.
3. Search a prefix by following edges; full word search also checks the terminal flag.

<details>
<summary>Hint 1</summary>
Sharing prefix nodes makes common prefixes cheap to store.
</details>

<details>
<summary>Hint 2</summary>
The root represents the empty prefix and can itself be terminal.
</details>

<details>
<summary>Complete Python solution</summary>

```python
class TrieNode:
    def __init__(self):
        self.children = {}
        self.terminal = False

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word):
        if not isinstance(word, str):
            raise ValueError("word must be a string")
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.terminal = True

    def _walk(self, text):
        if not isinstance(text, str):
            raise ValueError("text must be a string")
        node = self.root
        for char in text:
            if char not in node.children:
                return None
            node = node.children[char]
        return node

    def search(self, word):
        node = self._walk(word)
        return node is not None and node.terminal

    def starts_with(self, prefix):
        return self._walk(prefix) is not None
```

```python
trie_example = Trie()
trie_example.insert('cat')
assert trie_example.search('cat') and not trie_example.search('ca')
assert trie_example.starts_with('ca') and trie_example.starts_with('')
```
</details>

**Complexity:** Each operation is `O(L)` expected time for string length `L` with hash maps; insertion uses up to `O(L)` new nodes. Total trie storage is `O(total inserted characters + 1)`.

**Edge cases:** Empty prefix always matches; empty word matches only after insertion; invalid non-string arguments raise `ValueError`.

**Interview explanation:** I follow one edge per character and check a terminal flag to distinguish a word from its prefix.

**Variation:** Count words sharing a prefix by tracking counts at each node.

<a id="q100"></a>
### Q100. Single number (pairs plus one) (easy)

**Goal:** Given a nonempty integer sequence with exactly one value occurring once and every other value occurring exactly twice, return the singleton. Empty input or malformed frequencies raise `ValueError`.

**Example:** `[4, 1, 2, 1, 2]` -> `4`.

**Pattern:** [XOR cancellation](#pattern-xor-cancellation)

**Try it:**
1. Start an XOR accumulator at zero.
2. XOR every value into it.
3. Return the remaining singleton after pairs cancel.

<details>
<summary>Hint 1</summary>
A value XOR itself is zero.
</details>

<details>
<summary>Hint 2</summary>
XOR is associative and commutative, so pairs need not be adjacent.
</details>

<details>
<summary>Complete Python solution</summary>

```python
def single_number(nums):
    if not nums:
        raise ValueError("input must not be empty")
    frequencies = {}
    answer = 0
    for value in nums:
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError("values must be integers")
        frequencies[value] = frequencies.get(value, 0) + 1
        answer ^= value
    counts = list(frequencies.values())
    if counts.count(1) != 1 or any(n not in (1, 2) for n in counts):
        raise ValueError("expected one singleton and pairs")
    return answer
```

```python
assert single_number([4, 1, 2, 1, 2]) == 4
assert single_number([-5, 0, 0]) == -5
```
</details>

**Complexity:** `O(n)` expected time and `O(n)` auxiliary space to validate frequencies for fixed-width values. Arbitrary-size Python integer operations also depend on operand bit width. If the frequency rule is guaranteed by the caller, XOR alone uses `O(1)` integer variables.

**Edge cases:** A singleton list returns its value; negative integers work; empty input raises `ValueError`. Malformed frequency patterns and noninteger values raise `ValueError`.

**Interview explanation:** I validate the promised frequencies, then use XOR because equal pairs cancel and zero leaves the singleton unchanged.

**Variation:** Find two values occurring once when every other value appears twice.
