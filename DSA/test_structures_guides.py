"""Execute and exercise the standalone Python examples in the three guides."""
import ast
from collections import deque
from pathlib import Path
import random
import re
import unittest

ROOT = Path(__file__).resolve().parent
GUIDES = {
    'stacks-queues.md': (49, 58),
    'graphs.md': (71, 78),
    'linked-lists.md': (79, 84),
}


def load_guide(name):
    text = (ROOT / name).read_text(encoding='utf-8')
    blocks = re.findall(r'^```python\s*\n(.*?)^```\s*$', text, re.MULTILINE | re.DOTALL)
    namespace = {'__name__': '__guide__'}
    for index, code in enumerate(blocks, 1):
        tree = ast.parse(code, filename=f'{name}:block{index}')
        exec(compile(tree, f'{name}:block{index}', 'exec'), namespace)
    return text, blocks, namespace


class GuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guides = {name: load_guide(name) for name in GUIDES}
        cls.stack = cls.guides['stacks-queues.md'][2]
        cls.graph = cls.guides['graphs.md'][2]
        cls.linked = cls.guides['linked-lists.md'][2]

    def test_structure_and_examples(self):
        for name, (first, last) in GUIDES.items():
            with self.subTest(guide=name):
                text, blocks, _ = self.guides[name]
                self.assertGreater(len(blocks), 2 * (last - first + 1))
                self.assertIn('[Back to the DSA index](README.md)', text)
                self.assertIn('```mermaid', text)
                self.assertIn('```text', text)
                sections = re.split(r'(?m)^<a id="q(\d+)"></a>\n(?=### Q)', text)
                self.assertEqual([int(x) for x in sections[1::2]], list(range(first, last + 1)))
                self.assertNotIn('### Q', sections[0])
                for number, body in zip(sections[1::2], sections[2::2]):
                    self.assertRegex(body, rf'^### Q{number}\. .+ \((easy|medium|hard)\)')
                    for label in ('Goal', 'Example', 'Pattern', 'Try it', 'Complexity', 'Edge cases', 'Interview explanation', 'Variation'):
                        self.assertIn(f'**{label}:**', body)
                    self.assertEqual(body.count('<summary>Hint '), 2)
                    solution = body.split('<summary>Complete Python solution</summary>', 1)[1].split('</details>', 1)[0]
                    self.assertEqual(solution.count('```python'), 2)
                    self.assertIn('assert ', solution)
                    link = re.search(r'\*\*Pattern:\*\* \[.*?\]\(#(.*?)\)', body).group(1)
                    headings = re.findall(r'^## (.+)$', sections[0], re.MULTILINE)
                    slugs = [re.sub(r'[^a-z0-9 -]', '', h.lower()).replace(' ', '-') for h in headings]
                    self.assertIn(link, slugs)

    def test_solutions_run_independently_with_shared_setup(self):
        for name in GUIDES:
            text, blocks, _ = self.guides[name]
            solutions = re.findall(
                r'<summary>Complete Python solution</summary>(.*?)</details>',
                text, re.DOTALL,
            )
            for number, solution in enumerate(solutions, 1):
                with self.subTest(guide=name, solution=number):
                    namespace = {'__name__': '__guide__'}
                    exec(compile(ast.parse(blocks[0]), name, 'exec'), namespace)
                    for code in re.findall(r'```python\n(.*?)\n```', solution, re.DOTALL):
                        exec(compile(ast.parse(code), name, 'exec'), namespace)

    def test_stack_problems(self):
        s = self.stack
        self.assertFalse(s['valid_parentheses']('a'))
        self.assertFalse(s['valid_parentheses'](')'))
        rng = random.Random(4900)
        for _ in range(250):
            values = [rng.randrange(-5, 6) for _ in range(rng.randrange(0, 25))]
            temperatures = [next((j - i for j in range(i + 1, len(values)) if values[j] > x), 0) for i, x in enumerate(values)]
            greater = [next((values[j] for j in range(i + 1, len(values)) if values[j] > x), None) for i, x in enumerate(values)]
            self.assertEqual(s['daily_temperatures'](values), temperatures)
            self.assertEqual(s['next_greater_element'](values), greater)
            if values:
                k = rng.randint(1, len(values))
                self.assertEqual(s['sliding_window_max'](values, k), [max(values[i:i+k]) for i in range(len(values)-k+1)])
        for k in (0, 1, -1):
            with self.assertRaises(ValueError):
                s['sliding_window_max']([], k)
        self.assertEqual(s['eval_rpn'](['-7', '3', '/']), -2)
        self.assertEqual(s['eval_rpn'](['7', '-3', '/']), -2)
        self.assertEqual(s['eval_rpn'](['-7', '-3', '/']), 2)
        with self.assertRaises(ZeroDivisionError):
            s['eval_rpn'](['1', '0', '/'])
        with self.assertRaises(ValueError):
            s['simplify_path']('relative')
        self.assertEqual(s['simplify_path']('/a/../../b//./'), '/b')
        minimum = s['MinStack']()
        mirror = []
        for _ in range(300):
            if not mirror or rng.choice((True, False)):
                value = rng.randrange(-8, 9)
                minimum.push(value)
                mirror.append(value)
            else:
                self.assertEqual(minimum.pop(), mirror.pop())
            if mirror:
                self.assertEqual(minimum.top(), mirror[-1])
                self.assertEqual(minimum.get_min(), min(mirror))
        for cls, fifo in ((s['MyQueue'], True), (s['MyStack'], False)):
            structure, mirror = cls(), deque()
            for _ in range(300):
                if not mirror or rng.choice((True, False)):
                    value = rng.randrange(100)
                    structure.push(value)
                    mirror.append(value)
                else:
                    expected = mirror.popleft() if fifo else mirror.pop()
                    self.assertEqual(structure.pop(), expected)
                if mirror:
                    self.assertEqual(structure.peek() if fifo else structure.top(), mirror[0] if fifo else mirror[-1])
            while mirror:
                self.assertEqual(structure.pop(), mirror.popleft() if fifo else mirror.pop())
            with self.assertRaises(IndexError):
                structure.pop()
        counter = s['RecentCounter']()
        timestamps = []
        t = 0
        for _ in range(200):
            t += rng.randrange(0, 100)
            timestamps.append(t)
            self.assertEqual(counter.ping(t), sum(x >= t - 3000 for x in timestamps))
        with self.assertRaises(ValueError):
            counter.ping(t - 1)
        self.assertEqual(counter.ping(t), sum(x >= t - 3000 for x in timestamps) + 1)

    def test_graph_clone_identity(self):
        graph = self.graph
        class EqualNode:
            __hash__ = None
            def __init__(self, value):
                self.value = value
                self.neighbors = []
            def __eq__(self, other):
                return isinstance(other, EqualNode) and self.value == other.value
        a, b = EqualNode(1), EqualNode(1)
        a.neighbors = [a, b, b]
        b.neighbors = [a]
        clone = graph['clone_graph'](a)
        self.assertIsNot(clone, a)
        self.assertIs(clone.neighbors[0], clone)
        self.assertIs(clone.neighbors[1], clone.neighbors[2])
        self.assertIsNot(clone.neighbors[1], clone)
        self.assertIs(clone.neighbors[1].neighbors[0], clone)

    def test_graph_randomized(self):
        g = self.graph
        rng = random.Random(7100)
        for _ in range(120):
            n = rng.randrange(0, 9)
            edges = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.3]
            adjacency = {i: [] for i in range(n)}
            for a, b in edges:
                adjacency[a].append(b)
                adjacency[b].append(a)
            seen = set()
            components = 0
            for start in range(n):
                if start in seen:
                    continue
                components += 1
                queue = deque([start])
                seen.add(start)
                while queue:
                    for neighbor in adjacency[queue.popleft()]:
                        if neighbor not in seen:
                            seen.add(neighbor)
                            queue.append(neighbor)
            self.assertEqual(g['count_components'](n, edges), components)
            if n:
                start, target = rng.randrange(n), rng.randrange(n)
                distances = {start: 0}
                queue = deque([start])
                while queue:
                    current = queue.popleft()
                    for neighbor in adjacency[current]:
                        if neighbor not in distances:
                            distances[neighbor] = distances[current] + 1
                            queue.append(neighbor)
                path = g['shortest_path'](adjacency, start, target)
                if target not in distances:
                    self.assertEqual(path, [])
                else:
                    self.assertEqual((path[0], path[-1], len(path)-1), (start, target, distances[target]))
                    self.assertTrue(all(b in adjacency[a] for a, b in zip(path, path[1:])))
            # Independently detect the first cycle-forming edge using reachability.
            partial = {i: [] for i in range(n)}
            expected = None
            for a, b in edges:
                queue, reached = deque([a]), {a}
                while queue:
                    for neighbor in partial[queue.popleft()]:
                        if neighbor not in reached:
                            reached.add(neighbor)
                            queue.append(neighbor)
                if b in reached:
                    expected = (a, b)
                    break
                partial[a].append(b)
                partial[b].append(a)
            self.assertEqual(g['redundant_connection'](edges), expected)
            # Eliminate prerequisite-free courses using repeated scans as an oracle.
            prereqs = [(i, j) for i in range(n) for j in range(n) if rng.random() < 0.12]
            done = set()
            while True:
                available = {i for i in range(n) if i not in done and all(pre in done for course, pre in prereqs if course == i)}
                if not available:
                    break
                done.update(available)
            self.assertEqual(g['can_finish'](n, prereqs), len(done) == n)

    def test_grid_randomized(self):
        g = self.graph
        rng = random.Random(7700)
        directions = ((1, 0), (-1, 0), (0, 1), (0, -1))
        for _ in range(100):
            rows, cols = rng.randint(1, 5), rng.randint(1, 5)
            grid = [[rng.choice('01') for _ in range(cols)] for _ in range(rows)]
            before = [row[:] for row in grid]
            unseen = {(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == '1'}
            count = 0
            while unseen:
                count += 1
                queue = [unseen.pop()]
                while queue:
                    r, c = queue.pop()
                    for dr, dc in directions:
                        neighbor = (r + dr, c + dc)
                        if neighbor in unseen:
                            unseen.remove(neighbor)
                            queue.append(neighbor)
            self.assertEqual(g['num_islands'](grid), count)
            self.assertEqual(grid, before)
            heights = [[rng.randrange(5) for _ in range(cols)] for _ in range(rows)]
            expected = []
            for r in range(rows):
                for c in range(cols):
                    seen, queue = {(r, c)}, [(r, c)]
                    while queue:
                        x, y = queue.pop()
                        for dx, dy in directions:
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < rows and 0 <= ny < cols and (nx, ny) not in seen and heights[nx][ny] <= heights[x][y]:
                                seen.add((nx, ny))
                                queue.append((nx, ny))
                    if any(x == 0 or y == 0 for x, y in seen) and any(x == rows-1 or y == cols-1 for x, y in seen):
                        expected.append((r, c))
            self.assertEqual(g['pacific_atlantic'](heights), expected)
            oranges = [[rng.randrange(3) for _ in range(cols)] for _ in range(rows)]
            snapshot = [row[:] for row in oranges]
            reference = [row[:] for row in oranges]
            minutes = 0
            while True:
                newly = [(r, c) for r in range(rows) for c in range(cols) if reference[r][c] == 1 and any(0 <= r+dr < rows and 0 <= c+dc < cols and reference[r+dr][c+dc] == 2 for dr, dc in directions)]
                if not newly:
                    break
                for r, c in newly:
                    reference[r][c] = 2
                minutes += 1
            if any(1 in row for row in reference):
                minutes = -1
            self.assertEqual(g['oranges_rotting'](oranges), minutes)
            self.assertEqual(oranges, snapshot)

    def test_linked_list_randomized(self):
        l = self.linked
        rng = random.Random(7900)
        make, values = l['list_from_values'], l['list_values']
        for length in range(30):
            original = [rng.randrange(-5, 6) for _ in range(length)]
            head = make(original)
            nodes = []
            current = head
            while current:
                nodes.append(current)
                current = current.next
            middle = l['middle_node'](head)
            self.assertIs(middle, nodes[length // 2] if nodes else None)
            self.assertFalse(l['has_cycle'](head))
            reordered = l['reorder_list'](head)
            expected = []
            lo, hi = 0, length - 1
            while lo <= hi:
                expected.append(original[lo])
                if lo != hi:
                    expected.append(original[hi])
                lo += 1
                hi -= 1
            self.assertEqual(values(reordered), expected)
            self.assertFalse(l['has_cycle'](reordered))
            actual_nodes = []
            current = reordered
            while current:
                actual_nodes.append(current)
                current = current.next
            self.assertEqual({id(x) for x in actual_nodes}, {id(x) for x in nodes})
            self.assertEqual(values(l['reverse_list'](make(original))), original[::-1])
            for n in range(1, length + 1):
                head = make(original)
                target = head
                for _ in range(length - n):
                    target = target.next
                result = l['remove_nth_from_end'](head, n)
                self.assertEqual(values(result), original[:length-n] + original[length-n+1:])
                self.assertIsNone(target.next)
            for n in (0, -1, length + 1):
                head = make(original)
                with self.assertRaises(ValueError):
                    l['remove_nth_from_end'](head, n)
                self.assertEqual(values(head), original)
            a = sorted(rng.randrange(-5, 6) for _ in range(length))
            b = sorted(rng.randrange(-5, 6) for _ in range(30 - length))
            self.assertEqual(values(l['merge_two_lists'](make(a), make(b))), sorted(a + b))
        for entry in range(6):
            head = make(range(6))
            node = head
            chain = []
            while node:
                chain.append(node)
                node = node.next
            chain[-1].next = chain[entry]
            self.assertTrue(l['has_cycle'](head))


if __name__ == '__main__':
    unittest.main()
