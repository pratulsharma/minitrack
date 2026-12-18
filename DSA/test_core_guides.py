"""Execute published snippets, then independently check the core guides."""

import ast
from collections import Counter, deque
import math
from pathlib import Path
import random
import re
import unittest


ROOT = Path(__file__).resolve().parent


def load_guide(name):
    namespace = {"__name__": f"guide_{name}"}
    text = (ROOT / name).read_text()
    blocks = re.findall(r"^```python\n(.*?)^```", text, re.M | re.S)
    if not blocks:
        raise AssertionError(f"No Python blocks in {name}")
    for index, block in enumerate(blocks, 1):
        source = f"{name}:block-{index}"
        ast.parse(block, filename=source)
        exec(compile(block, source, "exec"), namespace)
    return namespace


class CoreGuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.arrays = load_guide("arrays-hashing.md")
        cls.trees = load_guide("tree.md")

    def test_array_examples_and_errors(self):
        a = self.arrays
        self.assertEqual(a["frequency_pattern"]("aab"), {"a": 2, "b": 1})
        self.assertEqual(a["prefix_pattern"]([2, -1, 3]), [0, 2, 1, 4])
        self.assertEqual(a["product_except_self"]([]), [])
        self.assertEqual(a["product_except_self"]([0, 2, 3]), [6, 0, 0])
        self.assertFalse(a["isomorphic"]("ab", "a"))
        self.assertFalse(a["word_pattern"]("abba", "dog cat cat fish"))
        self.assertEqual(a["longest_common_prefix"](["same"]), "same")
        self.assertFalse(a["valid_anagram"]("a", "A"))
        self.assertEqual(a["group_anagrams"]([]), [])
        with self.assertRaises(ValueError):
            a["top_k_frequent"]([1], 2)
        with self.assertRaises(ValueError):
            a["top_k_frequent"]([1], -1)
        with self.assertRaises(IndexError):
            a["RangeSum"]([]).sum_range(0, 0)
        with self.assertRaises(IndexError):
            a["RangeSum"]([1]).sum_range(-1, 0)
        original = [1, 2]
        query = a["RangeSum"](original)
        original[0] = 100
        self.assertEqual(query.sum_range(0, 1), 3)
        board = [list("123456789"), list("456789123"), list("789123456"),
                 list("234567891"), list("567891234"), list("891234567"),
                 list("345678912"), list("678912345"), list("912345678")]
        self.assertTrue(a["valid_sudoku"](board))
        board[0][0] = "2"
        self.assertFalse(a["valid_sudoku"](board))

    def test_random_array_oracles(self):
        rng = random.Random(100)
        a = self.arrays
        for _ in range(250):
            nums = [rng.randrange(-4, 5) for _ in range(rng.randrange(10))]
            target = rng.randrange(-8, 9)
            with self.subTest(nums=nums, target=target):
                pairs = [(i, j) for i in range(len(nums))
                         for j in range(i + 1, len(nums))
                         if nums[i] + nums[j] == target]
                found = a["two_sum"](nums, target)
                self.assertEqual(found is not None, bool(pairs))
                if found is not None:
                    self.assertIn(tuple(found), pairs)
                self.assertEqual(a["contains_duplicate"](nums),
                                 len(nums) != len(set(nums)))
                counts = Counter(nums)
                majority = next((v for v, c in counts.items()
                                 if c > len(nums) // 2), None)
                self.assertEqual(a["majority_element"](nums), majority)
                products = [math.prod(nums[:i] + nums[i + 1:])
                            for i in range(len(nums))]
                self.assertEqual(a["product_except_self"](nums), products)
                expected_count = sum(sum(nums[i:j]) == target
                                     for i in range(len(nums))
                                     for j in range(i + 1, len(nums) + 1))
                self.assertEqual(a["subarray_sum"](nums, target), expected_count)
                pivots = [i for i in range(len(nums))
                          if sum(nums[:i]) == sum(nums[i + 1:])]
                self.assertEqual(a["pivot_index"](nums),
                                 pivots[0] if pivots else -1)
                longest = 0
                ordered = sorted(set(nums))
                run = 0
                for i, value in enumerate(ordered):
                    run = run + 1 if i and value == ordered[i - 1] + 1 else 1
                    longest = max(longest, run)
                self.assertEqual(a["longest_consecutive"](nums), longest)
                for k in range(len(counts) + 1):
                    result = a["top_k_frequent"](nums, k)
                    self.assertEqual(len(result), k)
                    self.assertEqual(len(set(result)), k)
                    if k:
                        self.assertEqual(sorted(counts[v] for v in result),
                                         sorted(counts.values(), reverse=True)[:k][::-1])
                query = a["RangeSum"](nums)
                for i in range(len(nums)):
                    for j in range(i, len(nums)):
                        self.assertEqual(query.sum_range(i, j), sum(nums[i:j + 1]))
                n = len(nums)
                missing = rng.randrange(n + 1)
                complete = [i for i in range(n + 1) if i != missing]
                rng.shuffle(complete)
                self.assertEqual(a["missing_number"](complete), missing)

    def test_random_string_and_matrix_oracles(self):
        rng = random.Random(22)
        a = self.arrays
        for _ in range(150):
            text = "".join(rng.choices("abc", k=rng.randrange(20)))
            other = "".join(rng.choices("abc", k=rng.randrange(20)))
            self.assertEqual(a["valid_anagram"](text, other),
                             sorted(text) == sorted(other))
            self.assertEqual(a["can_construct"](text, other),
                             not (Counter(text) - Counter(other)))
            unique = next((i for i, c in enumerate(text) if text.count(c) == 1), -1)
            self.assertEqual(a["first_unique_char"](text), unique)
            chars = list(text)
            expected = []
            i = 0
            while i < len(text):
                j = i + 1
                while j < len(text) and text[j] == text[i]:
                    j += 1
                expected.append(text[i])
                if j - i > 1:
                    expected.extend(str(j - i))
                i = j
            size = a["compress"](chars)
            self.assertEqual(chars[:size], expected)
            r, c = rng.randrange(1, 6), rng.randrange(1, 6)
            matrix = [[rng.randrange(4) for _ in range(c)] for _ in range(r)]
            expected_matrix = [
                [0 if 0 in matrix[i] or any(row[j] == 0 for row in matrix)
                 else matrix[i][j] for j in range(c)] for i in range(r)
            ]
            changed = [row[:] for row in matrix]
            a["set_zeroes"](changed)
            self.assertEqual(changed, expected_matrix)
            remaining = {(i, j) for i in range(r) for j in range(c)}
            i = j = direction = 0
            directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
            expected_spiral = []
            while remaining:
                expected_spiral.append(matrix[i][j])
                remaining.remove((i, j))
                if not remaining:
                    break
                di, dj = directions[direction]
                if (i + di, j + dj) not in remaining:
                    direction = (direction + 1) % 4
                    di, dj = directions[direction]
                i, j = i + di, j + dj
            self.assertEqual(a["spiral_order"](matrix), expected_spiral)

    def test_tree_examples_and_pattern_cards(self):
        t = self.trees
        root = t["root"]
        self.assertEqual(t["preorder"](root), [8, 3, 1, 6, 10, 14])
        self.assertEqual([n.value for n, _ in t["dfs_depth_pattern"](root)],
                         t["preorder"](root))
        self.assertEqual([[n.value for n in level]
                          for level in t["bfs_level_pattern"](root)],
                         t["level_order"](root))
        self.assertEqual([n.value for n in t["inorder_pattern"](root)],
                         t["inorder"](root))
        self.assertEqual([n.value for n in t["postorder_pattern"](root)],
                         [1, 6, 3, 14, 10, 8])
        self.assertEqual(t["max_depth"](root), 3)
        self.assertEqual(t["min_depth"](root), 3)
        self.assertTrue(t["has_path_sum"](root, 12))
        self.assertFalse(t["has_path_sum"](root, 11))
        self.assertEqual(t["kth_smallest"](root, 3), 6)
        self.assertIsNone(t["kth_smallest"](root, 0))
        self.assertIsNone(t["kth_smallest"](root, 7))
        self.assertEqual(t["diameter"](root), 4)
        self.assertEqual(t["max_path_sum"](root), 41)
        self.assertIs(t["lowest_common_ancestor"](root, root.left, root.left.right),
                      root.left)
        self.assertIsNone(t["lowest_common_ancestor"](root, root, t["TreeNode"](8)))
        self.assertTrue(t["is_valid_bst"](root))
        node = t["TreeNode"]
        self.assertFalse(t["is_valid_bst"](node(8, node(3), node(10, node(6)))))
        self.assertFalse(t["is_valid_bst"](node(8, node(8))))
        self.assertEqual(t["max_path_sum"](node(-5)), -5)
        for function in ["preorder", "inorder", "level_order"]:
            self.assertEqual(t[function](None), [])
        for function in ["max_depth", "min_depth", "diameter"]:
            self.assertEqual(t[function](None), 0)
        self.assertFalse(t["has_path_sum"](None, 0))
        self.assertIsNone(t["max_path_sum"](None))
        self.assertTrue(t["is_valid_bst"](None))
        self.assertEqual(t["serialize"](None), [])
        self.assertIsNone(t["deserialize"]([]))

    def test_random_tree_oracles(self):
        t = self.trees
        rng = random.Random(59)
        for _ in range(150):
            nodes = [t["TreeNode"](rng.randrange(-9, 10))
                     for _ in range(rng.randrange(1, 20))]
            root = nodes[0]
            slots = [(root, "left"), (root, "right")]
            parents = {root: None}
            adjacency = {node: [] for node in nodes}
            for node in nodes[1:]:
                parent, side = slots.pop(rng.randrange(len(slots)))
                setattr(parent, side, node)
                parents[node] = parent
                adjacency[parent].append(node)
                adjacency[node].append(parent)
                slots.extend([(node, "left"), (node, "right")])
            longest = 0
            best_sum = -math.inf
            for start in nodes:
                stack = [(start, None, 0, start.value)]
                while stack:
                    node, parent, distance, total = stack.pop()
                    longest = max(longest, distance)
                    best_sum = max(best_sum, total)
                    for child in adjacency[node]:
                        if child is not parent:
                            stack.append((child, node, distance + 1,
                                          total + child.value))
            self.assertEqual(t["diameter"](root), longest)
            self.assertEqual(t["max_path_sum"](root), best_sum)
            encoded = t["serialize"](root)
            self.assertEqual(len(encoded), 2 * len(nodes) + 1)
            self.assertEqual(t["serialize"](t["deserialize"](encoded)), encoded)
            queue = deque([(root, 1, root.value)])
            leaf_depths, sums = [], set()
            deepest = 0
            while queue:
                node, depth, total = queue.popleft()
                deepest = max(deepest, depth)
                if node.left is None and node.right is None:
                    leaf_depths.append(depth)
                    sums.add(total)
                for child in (node.left, node.right):
                    if child is not None:
                        queue.append((child, depth + 1, total + child.value))
            self.assertEqual(t["max_depth"](root), deepest)
            self.assertEqual(t["min_depth"](root), min(leaf_depths))
            for target in range(-10, 11):
                self.assertEqual(t["has_path_sum"](root, target), target in sums)
            p, q = rng.choice(nodes), rng.choice(nodes)
            ancestors = set()
            current = p
            while current is not None:
                ancestors.add(current)
                current = parents[current]
            current = q
            while current not in ancestors:
                current = parents[current]
            self.assertIs(t["lowest_common_ancestor"](root, p, q), current)

    def test_deep_tree_avoids_recursion_limit(self):
        t = self.trees
        root = t["TreeNode"](0)
        current = root
        for value in range(1, 3000):
            current.right = t["TreeNode"](value)
            current = current.right
        self.assertEqual(t["max_depth"](root), 3000)
        self.assertEqual(t["min_depth"](root), 3000)
        self.assertEqual(t["diameter"](root), 2999)
        self.assertTrue(t["is_valid_bst"](root))
        self.assertEqual(t["kth_smallest"](root, 3000), 2999)
        self.assertEqual(t["serialize"](t["deserialize"](t["serialize"](root))),
                         t["serialize"](root))


class CurriculumStructureTests(unittest.TestCase):
    def test_exactly_100_linked_questions(self):
        readme = (ROOT / "README.md").read_text()
        checklist = re.findall(r"^- \[ \] \[Q(\d+)\. .*?\]\(([^)]+)\)$",
                               readme, re.M)
        self.assertEqual([int(number) for number, _ in checklist],
                         list(range(1, 101)))
        all_ids = []
        for name in sorted({target.split("#")[0] for _, target in checklist}):
            text = (ROOT / name).read_text()
            ids = re.findall(r'<a id="q(\d+)"></a>', text)
            all_ids.extend(map(int, ids))
            self.assertEqual(text.count("<details>"), text.count("</details>"), name)
            self.assertEqual(len(re.findall(r"^```", text, re.M)) % 2, 0, name)
            self.assertIn("```mermaid", text, name)
            self.assertNotRegex(text, r"(?m)^[ \t]*\.\.\.[ \t]*$")
        self.assertEqual(sorted(all_ids), list(range(1, 101)))
        for number, target in checklist:
            file, anchor = target.split("#")
            self.assertIn(f'<a id="{anchor}"></a>', (ROOT / file).read_text(),
                          f"Q{number}")

    def test_local_links_and_new_file_whitespace(self):
        files = [ROOT / "README.md", *ROOT.glob("*.md")]
        for file in set(files):
            text = file.read_text()
            explicit = set(re.findall(r'<a id="([^"]+)"></a>', text))
            headings = set()
            for heading in re.findall(r"^#{1,6} (.+)$", text, re.M):
                heading = re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")
                headings.add(heading)
            for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
                if re.match(r"[a-z]+://", target):
                    continue
                filename, _, anchor = target.partition("#")
                dest = file.parent / filename if filename else file
                self.assertTrue(dest.is_file(), f"{file.name}: {target}")
                if anchor:
                    other = dest.read_text()
                    anchors = set(re.findall(r'<a id="([^"]+)"></a>', other))
                    for heading in re.findall(r"^#{1,6} (.+)$", other, re.M):
                        anchors.add(re.sub(r"[^\w -]", "", heading.lower())
                                    .replace(" ", "-"))
                    self.assertIn(anchor, anchors, f"{file.name}: {target}")
            self.assertTrue(text.endswith("\n"), file.name)
            if file.name != "tree.md":
                self.assertNotRegex(text, r"(?m)[ \t]+$", file.name)


if __name__ == "__main__":
    unittest.main()
