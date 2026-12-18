# Linked lists: iterative interview patterns

[Back to the DSA index](README.md)

A singly linked list stores a value and a `next` reference in each node. A head may be `None`. Run the shared definitions first, then any individual solution and its assertions. All snippets also execute in order in one namespace. Unless stated otherwise, inputs must be acyclic; mutation and return contracts are specified for each question.

```python
class ListNode:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


def list_from_values(values):
    dummy = ListNode(None)
    tail = dummy
    for value in values:
        tail.next = ListNode(value)
        tail = tail.next
    return dummy.next


def list_values(head):
    values = []
    while head is not None:
        values.append(head.value)
        head = head.next
    return values
```

```text
head -> [1|*] -> [2|*] -> [3|None]
             slow ->      fast ->
reverse: None <- [1] <- [2] <- [3] <- new head
```

```mermaid
flowchart TD
  A[List problem] --> B{Need a position or cycle?}
  B -->|Yes| C[Two pointers]
  B -->|No| D{Changing links?}
  D -->|Yes| E[Save next then rewire]
  D -->|Merge heads| F[Dummy head and tail]
```

## Pattern: Rewire pointers

**Invariant:** The processed prefix has the desired links, and a saved next reference keeps the unprocessed suffix reachable. Never overwrite the only link to nodes still needed.

```python
def reverse_pattern(head):
    previous = None
    current = head
    while current is not None:
        following = current.next
        current.next = previous
        previous = current
        current = following
    return previous

assert list_values(reverse_pattern(list_from_values([1, 2]))) == [2, 1]
```

| Questions | Why it applies |
|---|---|
| Q79 | Reverse one link at a time. |
| Q84 | Reverse a suffix and interleave two halves. |

## Pattern: Dummy head and tail

**Invariant:** A dummy precedes the output; the tail ends the completed prefix, and remaining input nodes are still reachable. It removes special handling for a changed head.

```python
def copy_pattern(head):
    dummy = ListNode(None)
    tail = dummy
    while head is not None:
        tail.next = ListNode(head.value)
        tail = tail.next
        head = head.next
    return dummy.next

assert list_values(copy_pattern(list_from_values([1, 2]))) == [1, 2]
```

| Questions | Why it applies |
|---|---|
| Q80 | Append the smaller of two current nodes. |
| Q83 | Give head removal a predecessor. |

## Pattern: Two pointers

**Invariant:** The pointers maintain a useful distance or speed relationship; their relative position reveals the desired node without storing the whole list.

```python
def middle_pattern(head):
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
    return slow

assert middle_pattern(list_from_values([1, 2, 3, 4])).value == 3
```

| Questions | Why it applies |
|---|---|
| Q81, Q82 | Fast moves twice as quickly to detect a cycle or find the middle. |
| Q83 | A fixed gap identifies the predecessor of the nth-from-end node. |
| Q84 | Locate the midpoint before splitting. |

<a id="q79"></a>
### Q79. Reverse linked list (easy)

**Goal:** Reverse an acyclic list in place and return its new head; reuse nodes and change their `next` pointers.

**Example:** `1 -> 2 -> 3` becomes `3 -> 2 -> 1`.

**Pattern:** [See the pattern](#pattern-rewire-pointers).

**Try it:**
1. Save the next node.
2. Point the current node backward.
3. Advance both pointers until done.

<details>
<summary>Hint 1</summary>

You need a reference to the next node before changing the link.

</details>

<details>
<summary>Hint 2</summary>

The previous pointer becomes the new head.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def reverse_list(head):
    previous = None
    current = head
    while current is not None:
        following = current.next
        current.next = previous
        previous = current
        current = following
    return previous
```

```python
head = list_from_values([1, 2, 3])
assert list_values(reverse_list(head)) == [3, 2, 1]
assert head.next is None and reverse_list(None) is None
```

</details>

**Complexity:** O(n) time and O(1) auxiliary space.

**Edge cases:** Empty list, one node, and a long list.

**Interview explanation:** I preserve the unprocessed suffix before reversing each link and return the final previous node.

**Variation:** Reverse only a specified sublist.

<a id="q80"></a>
### Q80. Merge two sorted lists (easy)

**Goal:** Merge two sorted, acyclic, disjoint lists in nondecreasing order by reusing and rewiring their nodes; return the merged head. Ties take from the first list.

**Example:** `1 -> 3` and `1 -> 2` become `1 -> 1 -> 2 -> 3`.

**Pattern:** [See the pattern](#pattern-dummy-head-and-tail).

**Try it:**
1. Create a dummy and tail.
2. Attach the smaller current node.
3. Attach the remaining suffix.

<details>
<summary>Hint 1</summary>

The tail marks the end of the merged prefix.

</details>

<details>
<summary>Hint 2</summary>

A dummy makes an empty prefix easy to handle.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def merge_two_lists(first, second):
    dummy = ListNode(None)
    tail = dummy
    while first is not None and second is not None:
        if first.value <= second.value:
            tail.next = first
            first = first.next
        else:
            tail.next = second
            second = second.next
        tail = tail.next
    tail.next = first if first is not None else second
    return dummy.next
```

```python
a = list_from_values([1, 3])
b = list_from_values([1, 2])
merged = merge_two_lists(a, b)
assert merged is a and list_values(merged) == [1, 1, 2, 3]
assert merge_two_lists(None, None) is None
```

</details>

**Complexity:** O(n + m) time and O(1) auxiliary space.

**Edge cases:** Empty lists, duplicate values, and unequal lengths. Inputs must not share nodes.

**Interview explanation:** I append the smaller head to a growing chain and attach the remaining suffix.

**Variation:** Merge without mutating either input by allocating new nodes.

<a id="q81"></a>
### Q81. Linked list cycle (easy)

**Goal:** Return whether a singly linked list contains a cycle, without mutating it.

**Example:** `1 -> 2 -> 3 -> 2` -> True; `1 -> None` -> False.

**Pattern:** [See the pattern](#pattern-two-pointers).

**Try it:**
1. Advance slow by one and fast by two.
2. If they meet there is a cycle.
3. If fast reaches the end there is no cycle.

<details>
<summary>Hint 1</summary>

Inside a cycle the faster pointer eventually catches the slower one.

</details>

<details>
<summary>Hint 2</summary>

Compare nodes by identity, not by stored value.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def has_cycle(head):
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False
```

```python
a = ListNode(1)
a.next = a
assert has_cycle(a)
assert not has_cycle(list_from_values([1, 1]))
assert not has_cycle(None)
```

</details>

**Complexity:** O(n) time and O(1) auxiliary space, where n is the number of distinct reachable nodes.

**Edge cases:** Empty list, self-loop, repeated values, and a cycle after a long prefix.

**Interview explanation:** I move two pointers at different speeds: they meet in a cycle or the fast pointer reaches the end.

**Variation:** Find the node where the cycle starts.

<a id="q82"></a>
### Q82. Middle of linked list (easy)

**Goal:** Return the middle node of an acyclic list without mutation; for even lengths return the second middle, and for empty input return `None`.

**Example:** `1 -> 2 -> 3 -> 4` -> node 3.

**Pattern:** [See the pattern](#pattern-two-pointers).

**Try it:**
1. Start slow and fast at the head.
2. Move slow one step for every two fast steps.
3. Return slow when fast cannot advance twice.

<details>
<summary>Hint 1</summary>

The fast pointer travels twice as far.

</details>

<details>
<summary>Hint 2</summary>

Starting both at head chooses the second middle for even lengths.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def middle_node(head):
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
    return slow
```

```python
assert middle_node(list_from_values([1, 2, 3, 4])).value == 3
assert middle_node(list_from_values([1])).value == 1
assert middle_node(None) is None
```

</details>

**Complexity:** O(n) time and O(1) auxiliary space.

**Edge cases:** Empty list, one node, and odd or even lengths.

**Interview explanation:** I advance fast twice as quickly so slow lands at the middle, choosing the second one for even lengths.

**Variation:** Return the first middle instead.

<a id="q83"></a>
### Q83. Remove nth node from end (medium)

**Goal:** Remove the nth node from the end of an acyclic list in place and return the possibly changed head. Require `1 <= n <= length`; otherwise raise `ValueError` without mutation. The removed node is detached.

**Example:** `1 -> 2 -> 3 -> 4 -> 5`, n=2 -> `1 -> 2 -> 3 -> 5`.

**Pattern:** [See the pattern](#pattern-two-pointers).

**Try it:**
1. Put a dummy before the head.
2. Advance fast n nodes or reject invalid n.
3. Advance both until fast is last.
4. Unlink and detach slow.next.

<details>
<summary>Hint 1</summary>

Keep a gap of n nodes between fast and slow.

</details>

<details>
<summary>Hint 2</summary>

A dummy supplies the predecessor even when removing the head.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def remove_nth_from_end(head, n):
    if n < 1:
        raise ValueError('n must be positive')
    dummy = ListNode(None, head)
    fast = dummy
    for _ in range(n):
        fast = fast.next
        if fast is None:
            raise ValueError('n exceeds list length')
    slow = dummy
    while fast.next is not None:
        fast = fast.next
        slow = slow.next
    removed = slow.next
    slow.next = removed.next
    removed.next = None
    return dummy.next
```

```python
head = list_from_values([1, 2, 3, 4, 5])
assert list_values(remove_nth_from_end(head, 2)) == [1, 2, 3, 5]
assert remove_nth_from_end(ListNode(1), 1) is None
```

</details>

**Complexity:** O(n + length) time and O(1) auxiliary space; for valid n this is O(length).

**Edge cases:** Remove head or tail, singleton, invalid n, and empty list. Invalid n leaves links unchanged.

**Interview explanation:** I maintain a fixed gap so slow stops just before the target, even when it is the head.

**Variation:** Remove the kth node from the start in one pass.

<a id="q84"></a>
### Q84. Reorder list (medium)

```text
original: 1 -> 2 -> 3 -> 4 -> 5
split:    1 -> 2 -> 3     4 -> 5
reverse:  1 -> 2 -> 3     5 -> 4
weave:    1 -> 5 -> 2 -> 4 -> 3
save each next link before replacing it
```

**Goal:** Rewire an acyclic list in place as first, last, second, second-last, and so on. Return the original head; reuse every node exactly once.

**Example:** `1 -> 2 -> 3 -> 4 -> 5` becomes `1 -> 5 -> 2 -> 4 -> 3`.

**Pattern:** [See the pattern](#pattern-rewire-pointers).

**Try it:**
1. Find the end of the first half.
2. Split and reverse the second half.
3. Interleave nodes from both halves.

<details>
<summary>Hint 1</summary>

The first half should contain the extra node when length is odd.

</details>

<details>
<summary>Hint 2</summary>

Split before reversing so the resulting list cannot cycle.

</details>

<details>
<summary>Complete Python solution</summary>

```python
def reorder_list(head):
    if head is None or head.next is None:
        return head
    slow = fast = head
    while fast.next is not None and fast.next.next is not None:
        slow = slow.next
        fast = fast.next.next
    second = slow.next
    slow.next = None
    previous = None
    while second is not None:
        following = second.next
        second.next = previous
        previous = second
        second = following
    first, second = head, previous
    while second is not None:
        next_first = first.next
        next_second = second.next
        first.next = second
        second.next = next_first
        first, second = next_first, next_second
    return head
```

```python
head = list_from_values([1, 2, 3, 4, 5])
assert reorder_list(head) is head and list_values(head) == [1, 5, 2, 4, 3]
assert reorder_list(None) is None
assert list_values(reorder_list(list_from_values([1, 2, 3, 4]))) == [1, 4, 2, 3]
```

</details>

**Complexity:** O(n) time and O(1) auxiliary space.

**Edge cases:** Empty, one or two nodes, odd and even lengths; do not use cyclic input.

**Interview explanation:** I split at the midpoint, reverse the second half, and weave the halves without allocating nodes.

**Variation:** Reorder starting with the last node instead.
