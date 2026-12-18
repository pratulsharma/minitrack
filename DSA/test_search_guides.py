"""Execute the guides and check their algorithms against small brute-force models."""

import ast
from collections import Counter
from itertools import combinations
from pathlib import Path
import random
import re
import unittest


HERE = Path(__file__).resolve().parent
GUIDES = (
    ("two-pointers-sliding-window.md", range(23, 35)),
    ("sorting-search-intervals.md", range(35, 49)),
)


def load_guide(filename):
    text = (HERE / filename).read_text(encoding="utf-8")
    blocks = re.findall(r"```python\s*\n(.*?)```", text, re.DOTALL)
    namespace = {"__name__": "__guide__"}
    for index, code in enumerate(blocks, 1):
        ast.parse(code, filename=f"{filename}:block-{index}")
        exec(compile(code, f"{filename}:block-{index}", "exec"), namespace)
    return text, blocks, namespace


class GuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loaded = {filename: load_guide(filename) for filename, _ in GUIDES}
        cls.two = cls.loaded[GUIDES[0][0]][2]
        cls.search = cls.loaded[GUIDES[1][0]][2]

    def test_structure_and_python_blocks(self):
        for filename, ids in GUIDES:
            with self.subTest(filename=filename):
                text, blocks, _ = self.loaded[filename]
                self.assertGreaterEqual(len(blocks), 2 * len(ids) + 1)
                self.assertIn("[Back to the DSA index](README.md)", text)
                self.assertIn("```mermaid", text)
                self.assertIn("```text", text)
                headings = re.findall(r"^### Q(\d+)\. .+ \((?:easy|medium|hard)\)$", text, re.M)
                self.assertEqual(list(map(int, headings)), list(ids))
                for number in ids:
                    section = re.search(
                        rf'<a id="q{number}"></a>\n### Q{number}\. .*?'
                        rf'(?=\n<a id="q\d+"></a>|\Z)', text, re.S
                    )
                    self.assertIsNotNone(section, number)
                    section = section.group()
                    for marker in ("**Goal:**", "**Example:**", "**Pattern:**",
                                   "**Try it:**", "**Complexity:**", "**Edge cases:**",
                                   "**Interview explanation:** I", "**Variation:**"):
                        self.assertIn(marker, section)
                    self.assertEqual(section.count("<summary>Hint "), 2)
                    solution = section.split("<summary>Complete Python solution</summary>", 1)[1]
                    solution = solution.split("</details>", 1)[0]
                    self.assertEqual(len(re.findall(r"```python\n", solution)), 2)
                    self.assertIn("assert ", solution)

    def test_two_pointer_randomized(self):
        rng = random.Random(231)
        f = self.two
        for _ in range(250):
            values = [rng.randrange(-4, 5) for _ in range(rng.randrange(9))]
            ordered = sorted(values)
            target = rng.randrange(-8, 9)
            pairs = [(i, j) for i in range(len(ordered)) for j in range(i + 1, len(ordered))
                     if ordered[i] + ordered[j] == target]
            actual = f["two_sum_sorted"](ordered, target)
            self.assertTrue(actual in pairs if pairs else actual is None)
            before = values[:]
            triples = sorted({tuple(sorted(c)) for c in combinations(values, 3) if sum(c) == 0})
            self.assertEqual(f["three_sum"](values), triples)
            self.assertEqual(values, before)
            heights = [abs(x) for x in values]
            expected = max(((j - i) * min(heights[i], heights[j])
                            for i in range(len(heights)) for j in range(i + 1, len(heights))), default=0)
            self.assertEqual(f["max_water"](heights), expected)
            moved = values[:]
            self.assertIs(f["move_zeroes"](moved), moved)
            self.assertEqual(moved, [x for x in values if x != 0] + [0] * values.count(0))
            compact = ordered[:]
            length = f["remove_duplicates_sorted"](compact)
            self.assertEqual(compact[:length], sorted(set(values)))
            text = "".join(rng.choice("abC! 1") for _ in range(rng.randrange(9)))
            filtered = [c.lower() for c in text if c.isalnum()]
            self.assertEqual(f["valid_palindrome"](text), filtered == filtered[::-1])

    def test_windows_randomized(self):
        rng = random.Random(292)
        f = self.two
        for _ in range(250):
            text = "".join(rng.choice("abc") for _ in range(rng.randrange(9)))
            pattern = "".join(rng.choice("abc") for _ in range(rng.randrange(5)))
            substrings = [text[i:j] for i in range(len(text)) for j in range(i + 1, len(text) + 1)]
            expected_unique = max((len(s) for s in substrings if len(set(s)) == len(s)), default=0)
            self.assertEqual(f["longest_unique_substring"](text), expected_unique)
            k = rng.randrange(4)
            expected_replacement = max((len(s) for s in substrings
                                        if len(s) - max(Counter(s).values()) <= k), default=0)
            self.assertEqual(f["character_replacement"](text, k), expected_replacement)
            perm = not pattern or any(Counter(text[i:i + len(pattern)]) == Counter(pattern)
                                      for i in range(len(text) - len(pattern) + 1))
            self.assertEqual(f["contains_permutation"](pattern, text), perm)
            valid = [s for s in substrings if not (Counter(pattern) - Counter(s))]
            expected_window = min(valid, key=len) if pattern and valid else ""
            self.assertEqual(f["min_window"](text, pattern), expected_window)
            values = [rng.randrange(1, 7) for _ in range(rng.randrange(8))]
            target = rng.randrange(1, 20)
            expected_len = min((j - i for i in range(len(values)) for j in range(i + 1, len(values) + 1)
                                if sum(values[i:j]) >= target), default=0)
            self.assertEqual(f["min_subarray_len"](target, values), expected_len)
            if values:
                signed = [x - 4 for x in values]
                k = rng.randrange(1, len(signed) + 1)
                expected_average = max(sum(signed[i:i + k]) / k
                                       for i in range(len(signed) - k + 1))
                self.assertEqual(f["max_average"](signed, k), expected_average)
        for values, k in [([], 1), ([1], 0), ([1], 2)]:
            with self.assertRaises(ValueError):
                f["max_average"](values, k)

    def test_search_randomized(self):
        rng = random.Random(353)
        f = self.search
        for _ in range(250):
            values = sorted(rng.randrange(-5, 6) for _ in range(rng.randrange(12)))
            target = rng.randrange(-7, 8)
            indices = [i for i, v in enumerate(values) if v == target]
            self.assertEqual(f["binary_search"](values, target), indices[0] if indices else -1)
            self.assertEqual(f["search_insert"](values, target), sum(v < target for v in values))
            self.assertEqual(f["search_range"](values, target),
                             (indices[0], indices[-1]) if indices else (-1, -1))
            distinct = sorted(set(values))
            offset = rng.randrange(len(distinct)) if distinct else 0
            rotated = distinct[offset:] + distinct[:offset]
            self.assertEqual(f["search_rotated"](rotated, target),
                             rotated.index(target) if target in rotated else -1)
            self.assertEqual(f["find_min_rotated"](rotated), min(rotated) if rotated else None)
            rows, cols = rng.randrange(5), rng.randrange(5)
            flat = sorted(rng.randrange(-5, 6) for _ in range(rows * cols))
            matrix = [flat[i * cols:(i + 1) * cols] for i in range(rows)]
            self.assertEqual(f["search_matrix"](matrix, target), target in flat)
            piles = [rng.randrange(6) for _ in range(rng.randrange(7))]
            positive = sum(p > 0 for p in piles)
            hours = positive + rng.randrange(6)
            expected = (next(speed for speed in range(1, max(piles) + 1)
                             if sum((p + speed - 1) // speed for p in piles) <= hours)
                        if positive else 0)
            self.assertEqual(f["min_eating_speed"](piles, hours), expected)
        with self.assertRaises(ValueError):
            f["min_eating_speed"]([1, 2], 1)

    def test_sorting_and_intervals_randomized(self):
        rng = random.Random(424)
        f = self.search
        for _ in range(220):
            colors = [rng.randrange(3) for _ in range(rng.randrange(12))]
            expected = sorted(colors)
            self.assertIs(f["sort_colors"](colors), colors)
            self.assertEqual(colors, expected)
            a = sorted(rng.randrange(-3, 4) for _ in range(rng.randrange(6)))
            b = sorted(rng.randrange(-3, 4) for _ in range(rng.randrange(6)))
            target = a + [0] * len(b)
            original_b = b[:]
            self.assertIs(f["merge_sorted_arrays"](target, len(a), b), target)
            self.assertEqual(target, sorted(a + b))
            self.assertEqual(b, original_b)
            intervals = []
            for _ in range(rng.randrange(8)):
                a, b = sorted((rng.randrange(7), rng.randrange(7)))
                intervals.append([a, b])
            original = [row[:] for row in intervals]
            new = sorted((rng.randrange(7), rng.randrange(7)))
            def covered(ranges):
                return {i for a, b in ranges for i in range(a, b)}
            merged = f["merge_intervals"](intervals)
            self.assertEqual(covered(merged), covered(intervals))
            self.assertTrue(all(a < b for a, b in merged))
            self.assertTrue(all(merged[i][1] < merged[i + 1][0]
                                for i in range(len(merged) - 1)))
            inserted = f["insert_interval"](intervals, new)
            self.assertEqual(covered(inserted), covered(intervals + [new]))
            self.assertTrue(all(a < b for a, b in inserted))
            self.assertTrue(all(inserted[i][1] < inserted[i + 1][0]
                                for i in range(len(inserted) - 1)))
            nonempty = [pair for pair in intervals if pair[0] < pair[1]]
            max_kept = 0
            for size in range(len(nonempty) + 1):
                for subset in combinations(nonempty, size):
                    if all(sum(a <= t < b for a, b in subset) <= 1 for t in range(7)):
                        max_kept = max(max_kept, size)
            peak = max((sum(a <= t < b for a, b in nonempty) for t in range(7)), default=0)
            self.assertEqual(f["erase_overlap_intervals"](intervals), len(nonempty) - max_kept)
            self.assertEqual(f["can_attend_meetings"](intervals), peak <= 1)
            self.assertEqual(f["min_meeting_rooms"](intervals), peak)
            self.assertEqual(intervals, original)


if __name__ == "__main__":
    unittest.main()
