"""Executable contracts and deterministic cross-checks for the advanced DSA guides."""
import ast
import itertools
import random
import re
import unittest
from collections import Counter, deque
from pathlib import Path


ROOT = Path(__file__).resolve().parent
GUIDES = {
    'heaps.md': (85, 89),
    'backtracking.md': (90, 93),
    'dp-greedy.md': (94, 98),
    'tries-bits.md': (99, 100),
}
TITLES = [
    'Kth largest element', 'K closest points to origin', 'Merge k sorted linked lists',
    'Find median from data stream', 'Task scheduler (cooldown)', 'Subsets',
    'Permutations (distinct values)', 'Combination sum (distinct positive candidates unlimited reuse)',
    'Word search (grid restore/nonmutate contract)', 'Climbing stairs', 'House robber',
    'Coin change', 'Longest increasing subsequence', 'Jump game', 'Implement trie',
    'Single number (pairs plus one)',
]


def load_guide(name):
    text = (ROOT / name).read_text(encoding='utf-8')
    blocks = re.findall(r'^```python\s*\n(.*?)^```\s*$', text, re.M | re.S)
    namespace = {'__name__': '__guide__'}
    for number, code in enumerate(blocks, 1):
        tree = ast.parse(code, filename=f'{name}:block{number}')
        exec(compile(tree, f'{name}:block{number}', 'exec'), namespace)
    return text, namespace


def values(node):
    result = []
    while node:
        result.append(node.value)
        node = node.next
    return result


def reference_schedule(tasks, cooldown):
    labels = sorted(set(tasks))
    counts = tuple(tasks.count(label) for label in labels)
    queue = deque([(counts, (0,) * len(labels), 0)])
    seen = {(counts, (0,) * len(labels))}
    while queue:
        left, waits, time = queue.popleft()
        if not any(left):
            return time
        choices = [i for i in range(len(labels)) if left[i] and not waits[i]]
        if not choices:
            choices = [None]
        for choice in choices:
            next_left = list(left)
            next_waits = [max(0, wait - 1) for wait in waits]
            if choice is not None:
                next_left[choice] -= 1
                next_waits[choice] = cooldown
            state = (tuple(next_left), tuple(next_waits))
            if state not in seen:
                seen.add(state)
                queue.append((*state, time + 1))


def reference_word(board, word):
    if not word:
        return True
    rows, cols = len(board), len(board[0]) if board else 0
    stack = [(r, c, 0, frozenset({(r, c)})) for r in range(rows)
             for c in range(cols) if board[r][c] == word[0]]
    while stack:
        r, c, index, seen = stack.pop()
        if index == len(word) - 1:
            return True
        for nr, nc in ((r+1,c), (r-1,c), (r,c+1), (r,c-1)):
            if (0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen
                    and board[nr][nc] == word[index+1]):
                stack.append((nr, nc, index+1, seen | {(nr, nc)}))
    return False


class AdvancedGuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guides = {name: load_guide(name) for name in GUIDES}
        cls.heap = cls.guides['heaps.md'][1]
        cls.back = cls.guides['backtracking.md'][1]
        cls.dp = cls.guides['dp-greedy.md'][1]
        cls.trie = cls.guides['tries-bits.md'][1]

    def test_structure_and_python_fences(self):
        for name, (first, last) in GUIDES.items():
            text, _ = self.guides[name]
            self.assertIn('[Back to the DSA index](README.md)', text)
            self.assertIn('```mermaid', text)
            self.assertIn('```text', text)
            headings = list(re.finditer(r'^<a id="q(\d+)"></a>\n### Q(\d+)\. (.+?) \((easy|medium|hard)\)$', text, re.M))
            self.assertEqual([int(h.group(1)) for h in headings], list(range(first, last + 1)))
            for i, heading in enumerate(headings):
                number = int(heading.group(1))
                self.assertEqual(heading.group(2), str(number))
                self.assertEqual(heading.group(3), TITLES[number - 85])
                body = text[heading.end():headings[i+1].start() if i+1 < len(headings) else len(text)]
                for label in ('Goal', 'Example', 'Pattern', 'Try it', 'Complexity', 'Edge cases', 'Interview explanation', 'Variation'):
                    self.assertIn(f'**{label}:**', body, (name, number, label))
                self.assertIn('<summary>Hint 1</summary>', body)
                self.assertIn('<summary>Hint 2</summary>', body)
                solution = body.split('<summary>Complete Python solution</summary>', 1)[1].split('</details>', 1)[0]
                self.assertGreaterEqual(len(re.findall(r'^```python$', solution, re.M)), 2)
                self.assertIn('assert ', solution)
                self.assertRegex(body, r'\*\*Pattern:\*\*.*\]\(#pattern-')

    def test_heap_random_and_contracts(self):
        rng = random.Random(85)
        kth, closest = self.heap['kth_largest'], self.heap['k_closest']
        for _ in range(120):
            nums = [rng.randrange(-7, 8) for _ in range(rng.randrange(1, 16))]
            k = rng.randrange(1, len(nums)+1)
            original = nums[:]
            self.assertEqual(kth(nums, k), sorted(nums, reverse=True)[k-1])
            self.assertEqual(nums, original)
            points = [(rng.randrange(-4, 5), rng.randrange(-4, 5)) for _ in range(rng.randrange(12))]
            k = rng.randrange(len(points)+1)
            self.assertEqual(closest(points, k), sorted(points, key=lambda p: (p[0]**2+p[1]**2, p[0], p[1]))[:k])
        for args in [([], 1), ([1], 0), ([1], 1.0), ([1], 2)]:
            with self.assertRaises(ValueError):
                kth(*args)
        for args in [([], -1), ([(1,)], 0), ([(1, 2)], 0.5)]:
            with self.assertRaises(ValueError):
                closest(*args)

    def test_merge_and_median(self):
        node, merge = self.heap['ListNode'], self.heap['merge_k_lists']
        rng = random.Random(87)
        for _ in range(80):
            groups = [sorted(rng.randrange(-4, 5) for _ in range(rng.randrange(6))) for _ in range(rng.randrange(6))]
            heads = []
            for group in groups:
                head = None
                for item in reversed(group):
                    head = node(item, head)
                heads.append(head)
            result = merge(heads)
            self.assertEqual(values(result), sorted(itertools.chain.from_iterable(groups)))
            self.assertEqual([values(head) for head in heads], groups)
            if result and any(head is result for head in heads):
                self.fail('output must use new nodes')
        with self.assertRaises(ValueError):
            merge([node(2, node(1))])
        cycle = node(1)
        cycle.next = cycle
        with self.assertRaises(ValueError):
            merge([cycle])
        shared = node(1)
        with self.assertRaises(ValueError):
            merge([shared, shared])
        finder = self.heap['MedianFinder']()
        with self.assertRaises(ValueError):
            finder.find_median()
        seen = []
        for _ in range(100):
            item = rng.randrange(-20, 21)
            seen.append(item)
            finder.add_num(item)
            ordered = sorted(seen)
            n = len(ordered)
            expected = ordered[n//2] if n % 2 else (ordered[n//2-1] + ordered[n//2]) / 2
            self.assertEqual(finder.find_median(), expected)

    def test_scheduler_against_bfs(self):
        schedule = self.heap['least_interval']
        for a, b, c in itertools.product(range(4), repeat=3):
            tasks = ['A']*a + ['B']*b + ['C']*c
            for cooldown in range(4):
                self.assertEqual(schedule(tasks, cooldown), reference_schedule(tasks, cooldown), (tasks, cooldown))
        for bad in (-1, 1.2, True):
            with self.assertRaises(ValueError):
                schedule([], bad)

    def test_subsets_permutations_combinations(self):
        subsets, perms, combo = (self.back[k] for k in ('subsets', 'permutations_distinct', 'combination_sum'))
        for n in range(7):
            items = list(range(n))
            expected = {tuple(c) for r in range(n+1) for c in itertools.combinations(items, r)}
            self.assertEqual({tuple(x) for x in subsets(items)}, expected)
            self.assertEqual({tuple(x) for x in perms(items)}, set(itertools.permutations(items)))
        for fn in (subsets, perms):
            with self.assertRaises(ValueError):
                fn([1, 1])
        for candidates in ([], [1], [2, 3], [2, 4, 5], [1, 3, 5]):
            for target in range(13):
                expected = set()
                for counts in itertools.product(*(range(target//c+1) for c in candidates)):
                    if sum(c*n for c, n in zip(candidates, counts)) == target:
                        expected.add(tuple(c for c, n in zip(candidates, counts) for _ in range(n)))
                actual = combo(candidates, target)
                self.assertEqual({tuple(x) for x in actual}, expected)
                self.assertEqual(len(actual), len(expected))
        for candidates, target in [([0], 0), ([2, 2], 4), ([-1], 2), ([1], -1), ([True], 2)]:
            with self.assertRaises(ValueError):
                combo(candidates, target)

    def test_word_search(self):
        find = self.back['word_search']
        rng = random.Random(93)
        self.assertTrue(find([], ''))
        self.assertFalse(find([], 'A'))
        for _ in range(150):
            board = [[rng.choice('AB') for _ in range(3)] for _ in range(2)]
            before = [row[:] for row in board]
            word = ''.join(rng.choice('AB') for _ in range(rng.randrange(8)))
            self.assertEqual(find(board, word), reference_word(board, word), (board, word))
            self.assertEqual(board, before)
        for board in ([['A'], []], [['AB']], [[1]]):
            with self.assertRaises(ValueError):
                find(board, '')
        with self.assertRaises(ValueError):
            find([], None)

    def test_dp_and_greedy(self):
        stairs, rob, change, lis, jump = (self.dp[k] for k in ('climbing_stairs', 'house_robber', 'coin_change', 'longest_increasing_subsequence', 'jump_game'))
        self.assertEqual([stairs(n) for n in range(8)], [1, 1, 2, 3, 5, 8, 13, 21])
        rng = random.Random(94)
        for _ in range(120):
            arr = [rng.randrange(-3, 7) for _ in range(rng.randrange(9))]
            best = max((sum(arr[i] for i in range(len(arr)) if mask & (1 << i))
                        for mask in range(1 << len(arr)) if not mask & (mask << 1)), default=0)
            self.assertEqual(rob(arr), best)
            seqs = (c for size in range(len(arr)+1) for c in itertools.combinations(arr, size))
            expected = max((len(c) for c in seqs if all(a < b for a, b in zip(c, c[1:]))), default=0)
            self.assertEqual(lis(arr), expected)
            nums = [rng.randrange(4) for _ in arr]
            reachable = {0} if nums else set()
            for i in range(len(nums)):
                if i in reachable:
                    reachable.update(range(i+1, min(len(nums), i+nums[i]+1)))
            self.assertEqual(jump(nums), bool(nums) and len(nums)-1 in reachable)
        for coins in ([], [1], [2, 3], [2, 5, 7]):
            for amount in range(20):
                distances = [0] + [100] * amount
                for total in range(amount+1):
                    for coin in coins:
                        if total + coin <= amount:
                            distances[total+coin] = min(distances[total+coin], distances[total]+1)
                self.assertEqual(change(coins, amount), -1 if distances[amount] == 100 else distances[amount])
        for fn, args in [(stairs, (-1,)), (stairs, (1.5,)), (rob, (None,)),
                         (change, ([0], 0)), (change, ([], -1)), (jump, ([0, -1],))]:
            with self.assertRaises((ValueError, TypeError)):
                fn(*args)

    def test_trie_and_single_number(self):
        trie = self.trie['Trie']()
        words = ['', 'cat', 'car', 'cats', 'Dog']
        self.assertFalse(trie.search(''))
        self.assertTrue(trie.starts_with(''))
        for word in words:
            trie.insert(word)
            trie.insert(word)
        for word in words + ['ca', 'dog', 'cattle', '']:
            self.assertEqual(trie.search(word), word in words)
            self.assertEqual(trie.starts_with(word), any(w.startswith(word) for w in words))
        for method in (trie.insert, trie.search, trie.starts_with):
            with self.assertRaises(ValueError):
                method(None)
        single = self.trie['single_number']
        rng = random.Random(100)
        for _ in range(100):
            distinct = rng.sample(range(-100, 101), rng.randrange(1, 15))
            nums = [distinct[0]] + [x for x in distinct[1:] for _ in range(2)]
            rng.shuffle(nums)
            self.assertEqual(single(nums), distinct[0])
        for nums in ([], [1, 1], [1, 2], [1, 1, 1], [True]):
            with self.assertRaises(ValueError):
                single(nums)


if __name__ == '__main__':
    unittest.main()
