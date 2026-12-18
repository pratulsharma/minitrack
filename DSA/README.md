# 100 DSA Questions for Full-Stack Interviews

This is a **curated study priority**, not a statistically verified "100 most
asked" ranking. It emphasizes reusable patterns for general full-stack coding
rounds. Algorithms do not replace JavaScript/TypeScript, React, SQL, API,
testing, or system-design preparation.

## How to study

1. Learn the topic's pattern cards: recognition clue, invariant, code, and
   question mapping. An **invariant** is a fact that stays true during the loop.
2. Read a question's contract and example; explain a simple approach aloud.
3. Write your own solution before opening either hint or the solution.
4. Trace a diagram, test edge cases, and state time and auxiliary space costs.
5. Revisit without notes. Check a box only when you can explain and code it.

Use Python as in the existing tree guide. The algorithms use loops, explicit
stacks, and queues rather than recursive calls, including backtracking. Some
snippets use helpers defined earlier in the same topic: read from the top or
copy the named helper too. Examples assume the stated valid input constraints;
where invalid inputs are supported, the behavior is documented explicitly.

In Markdown Preview (`Cmd+Shift+V`), hints and solutions are expandable. Code is
visible in the source editor. Trees retain their original local numbering:
tree Problems 1-12 map to global **Q59-Q70**, without duplicated solutions.

## Distribution and learning order

| Topic | Questions | Count |
|---|---|---:|
| [Arrays, strings, maps and sets](./arrays-hashing.md) | Q1-Q22 | 22 |
| [Two pointers and sliding window](./two-pointers-sliding-window.md) | Q23-Q34 | 12 |
| [Sorting, binary search and intervals](./sorting-search-intervals.md) | Q35-Q48 | 14 |
| [Stacks and queues](./stacks-queues.md) | Q49-Q58 | 10 |
| [Trees and BSTs](./tree.md) | Q59-Q70 | 12 |
| [Graphs](./graphs.md) | Q71-Q78 | 8 |
| [Linked lists](./linked-lists.md) | Q79-Q84 | 6 |
| [Heaps and priority queues](./heaps.md) | Q85-Q89 | 5 |
| [Backtracking](./backtracking.md) | Q90-Q93 | 4 |
| [Dynamic programming and greedy](./dp-greedy.md) | Q94-Q98 | 5 |
| [Tries and bits](./tries-bits.md) | Q99-Q100 | 2 |
| **Total** | **Q1-Q100** | **100** |

This grouping is not a strict difficulty ladder. Read the stacks/queues
fundamentals before graph BFS or monotonic-window problems if those tools are
new. Treat hard problems as a second pass after the basic pattern is familiar.

## Pattern compass

Every topic includes actual Python pattern snippets and a mapping to questions.
Use this compass to decide which topic to revisit, rather than memorizing 100
unrelated answers.

```mermaid
flowchart TD
    A[What is the question asking?] --> B{Input and task}
    B -->|Membership or counting| C[Hash maps and sets]
    B -->|Contiguous range| D[Window or prefix sum]
    B -->|Sorted search space| E[Binary search or two pointers]
    B -->|Nested or next-greater work| F[Stack or monotonic structure]
    B -->|Connections and levels| G[DFS, BFS, or topological order]
    B -->|Repeated best candidates| H[Heap]
    B -->|Enumerate choices| I[Backtracking]
    B -->|Repeated subproblems| J[Dynamic programming]
```

```text
Problem -> clue -> invariant -> state -> update -> edge test -> complexity
           ^                                       |
           +-------------- revisit ----------------+
```

## 100-question checklist

### Arrays, strings, hash maps and sets

- [ ] [Q1. Two sum](./arrays-hashing.md#q1)
- [ ] [Q2. Contains duplicate](./arrays-hashing.md#q2)
- [ ] [Q3. Valid anagram](./arrays-hashing.md#q3)
- [ ] [Q4. Group anagrams](./arrays-hashing.md#q4)
- [ ] [Q5. Top k frequent elements](./arrays-hashing.md#q5)
- [ ] [Q6. Product of array except self](./arrays-hashing.md#q6)
- [ ] [Q7. Longest consecutive sequence](./arrays-hashing.md#q7)
- [ ] [Q8. Valid Sudoku](./arrays-hashing.md#q8)
- [ ] [Q9. Majority element](./arrays-hashing.md#q9)
- [ ] [Q10. Missing number](./arrays-hashing.md#q10)
- [ ] [Q11. Intersection of two arrays](./arrays-hashing.md#q11)
- [ ] [Q12. First unique character](./arrays-hashing.md#q12)
- [ ] [Q13. Ransom note](./arrays-hashing.md#q13)
- [ ] [Q14. Isomorphic strings](./arrays-hashing.md#q14)
- [ ] [Q15. Word pattern](./arrays-hashing.md#q15)
- [ ] [Q16. Subarray sum equals k](./arrays-hashing.md#q16)
- [ ] [Q17. Range sum query, immutable](./arrays-hashing.md#q17)
- [ ] [Q18. Pivot index](./arrays-hashing.md#q18)
- [ ] [Q19. Longest common prefix](./arrays-hashing.md#q19)
- [ ] [Q20. String compression](./arrays-hashing.md#q20)
- [ ] [Q21. Set matrix zeroes](./arrays-hashing.md#q21)
- [ ] [Q22. Spiral matrix](./arrays-hashing.md#q22)

### Two pointers and sliding window

- [ ] [Q23. Valid palindrome](./two-pointers-sliding-window.md#q23)
- [ ] [Q24. Two sum in a sorted array](./two-pointers-sliding-window.md#q24)
- [ ] [Q25. Three sum](./two-pointers-sliding-window.md#q25)
- [ ] [Q26. Container with most water](./two-pointers-sliding-window.md#q26)
- [ ] [Q27. Move zeroes](./two-pointers-sliding-window.md#q27)
- [ ] [Q28. Remove duplicates from sorted array](./two-pointers-sliding-window.md#q28)
- [ ] [Q29. Longest substring without repeating characters](./two-pointers-sliding-window.md#q29)
- [ ] [Q30. Longest repeating character replacement](./two-pointers-sliding-window.md#q30)
- [ ] [Q31. Permutation in string](./two-pointers-sliding-window.md#q31)
- [ ] [Q32. Minimum size subarray sum](./two-pointers-sliding-window.md#q32)
- [ ] [Q33. Maximum average subarray](./two-pointers-sliding-window.md#q33)
- [ ] [Q34. Minimum window substring](./two-pointers-sliding-window.md#q34)

### Sorting, binary search and intervals

- [ ] [Q35. Binary search](./sorting-search-intervals.md#q35)
- [ ] [Q36. Search insert position](./sorting-search-intervals.md#q36)
- [ ] [Q37. First and last position in sorted array](./sorting-search-intervals.md#q37)
- [ ] [Q38. Search rotated sorted array](./sorting-search-intervals.md#q38)
- [ ] [Q39. Find minimum in rotated sorted array](./sorting-search-intervals.md#q39)
- [ ] [Q40. Search a 2D matrix](./sorting-search-intervals.md#q40)
- [ ] [Q41. Koko eating bananas](./sorting-search-intervals.md#q41)
- [ ] [Q42. Sort colors](./sorting-search-intervals.md#q42)
- [ ] [Q43. Merge two sorted arrays](./sorting-search-intervals.md#q43)
- [ ] [Q44. Merge intervals](./sorting-search-intervals.md#q44)
- [ ] [Q45. Insert interval](./sorting-search-intervals.md#q45)
- [ ] [Q46. Non-overlapping intervals](./sorting-search-intervals.md#q46)
- [ ] [Q47. Meeting rooms](./sorting-search-intervals.md#q47)
- [ ] [Q48. Meeting rooms II](./sorting-search-intervals.md#q48)

### Stacks and queues

- [ ] [Q49. Valid parentheses](./stacks-queues.md#q49)
- [ ] [Q50. Min stack](./stacks-queues.md#q50)
- [ ] [Q51. Evaluate reverse Polish notation](./stacks-queues.md#q51)
- [ ] [Q52. Daily temperatures](./stacks-queues.md#q52)
- [ ] [Q53. Next greater element](./stacks-queues.md#q53)
- [ ] [Q54. Simplify Unix path](./stacks-queues.md#q54)
- [ ] [Q55. Queue using two stacks](./stacks-queues.md#q55)
- [ ] [Q56. Stack using queues](./stacks-queues.md#q56)
- [ ] [Q57. Sliding window maximum](./stacks-queues.md#q57)
- [ ] [Q58. Recent request counter](./stacks-queues.md#q58)

### Trees and BSTs

- [ ] [Q59. Preorder traversal](./tree.md#q59)
- [ ] [Q60. Maximum depth](./tree.md#q60)
- [ ] [Q61. Path sum](./tree.md#q61)
- [ ] [Q62. Level-order traversal](./tree.md#q62)
- [ ] [Q63. Minimum depth](./tree.md#q63)
- [ ] [Q64. Inorder traversal](./tree.md#q64)
- [ ] [Q65. Kth smallest in a BST](./tree.md#q65)
- [ ] [Q66. Validate a BST](./tree.md#q66)
- [ ] [Q67. Diameter of a binary tree](./tree.md#q67)
- [ ] [Q68. Binary tree maximum path sum](./tree.md#q68)
- [ ] [Q69. Lowest common ancestor](./tree.md#q69)
- [ ] [Q70. Serialize and deserialize a binary tree](./tree.md#q70)

### Graphs

- [ ] [Q71. Number of islands](./graphs.md#q71)
- [ ] [Q72. Clone graph](./graphs.md#q72)
- [ ] [Q73. Rotting oranges](./graphs.md#q73)
- [ ] [Q74. Course schedule](./graphs.md#q74)
- [ ] [Q75. Shortest path in an unweighted graph](./graphs.md#q75)
- [ ] [Q76. Connected components](./graphs.md#q76)
- [ ] [Q77. Pacific Atlantic water flow](./graphs.md#q77)
- [ ] [Q78. Redundant connection](./graphs.md#q78)

### Linked lists

- [ ] [Q79. Reverse linked list](./linked-lists.md#q79)
- [ ] [Q80. Merge two sorted lists](./linked-lists.md#q80)
- [ ] [Q81. Linked list cycle](./linked-lists.md#q81)
- [ ] [Q82. Middle of linked list](./linked-lists.md#q82)
- [ ] [Q83. Remove nth node from end](./linked-lists.md#q83)
- [ ] [Q84. Reorder list](./linked-lists.md#q84)

### Heaps and priority queues

- [ ] [Q85. Kth largest element](./heaps.md#q85)
- [ ] [Q86. K closest points to origin](./heaps.md#q86)
- [ ] [Q87. Merge k sorted linked lists](./heaps.md#q87)
- [ ] [Q88. Find median from data stream](./heaps.md#q88)
- [ ] [Q89. Task scheduler](./heaps.md#q89)

### Backtracking

- [ ] [Q90. Subsets](./backtracking.md#q90)
- [ ] [Q91. Permutations](./backtracking.md#q91)
- [ ] [Q92. Combination sum](./backtracking.md#q92)
- [ ] [Q93. Word search](./backtracking.md#q93)

### Dynamic programming and greedy

- [ ] [Q94. Climbing stairs](./dp-greedy.md#q94)
- [ ] [Q95. House robber](./dp-greedy.md#q95)
- [ ] [Q96. Coin change](./dp-greedy.md#q96)
- [ ] [Q97. Longest increasing subsequence](./dp-greedy.md#q97)
- [ ] [Q98. Jump game](./dp-greedy.md#q98)

### Tries and bit manipulation

- [ ] [Q99. Implement trie](./tries-bits.md#q99)
- [ ] [Q100. Single number](./tries-bits.md#q100)

## Full-stack interview connections

| Practice pattern | Application example |
|---|---|
| Hash maps and grouping | Join API results by ID; count grouped records |
| Read/write indices and windows | Process and compact ordered data |
| Interval ordering | Validate bookings and count concurrent meetings |
| Stack and queue | Parse nested data; process pending tasks |
| Trees | Traverse nested comments, folders, and menus |
| Graph traversal | Explore dependencies and relationships |
| Heap | Select top candidates and merge sorted streams |

These are intuition bridges, not claims that a coding snippet is a complete
production scheduler, database query planner, or distributed queue.

## Validation and review

From the repository root, no third-party packages are required:

```sh
python3 -m unittest discover -s DSA -p 'test_*guides.py'
```

The tests extract the actual Python blocks from the guides, compile and execute
them, run the embedded assertions, and add independent edge-case and randomized
checks. They also check the 100-question mapping and local Markdown links.

For each completed question, say:

> "My invariant is ____. I keep ____ as state. Each iteration does ____.
> This handles ____ edge cases. The time cost is ____ and auxiliary space is
> ____. This approach works because ____."
