import unittest

from analysis.archive_screen import screen


def step(*tools, result="ok", size=100, author="swe_agent"):
    return {
        "source": "agent", "extra": {"author": author},
        "tool_calls": [{"function_name": tool, "arguments": {"x": 1}} for tool in tools],
        "observation": {"content": result}, "metrics": {"prompt_tokens": size},
    }


class ArchiveScreenTest(unittest.TestCase):
    def test_batch_boundaries(self):
        counts = screen([step("a", "a", "a")])
        self.assertEqual(counts["within_step"], 1)
        self.assertEqual(counts["hit_2"], 0)
        counts = screen([step("a"), step("a", "b"), step("a")])
        self.assertEqual(counts["hit_3"], 1)
        self.assertEqual(counts["solo_hit_3"], 0)
        self.assertEqual(counts["identical_pair"], 0)

    def test_returns_and_changed_results(self):
        a = step("a")
        counts = screen([a, step("b"), a])
        self.assertEqual(counts["any_repeat"], 1)
        self.assertEqual(counts["hit_2"], 0)
        self.assertEqual(screen([a, step("a", result="new")])["identical_pair"], 0)
        self.assertEqual(screen([step("a", result=""), a, a])["identical_pair"], 1)

    def test_pair_candidate(self):
        a, b = step("a"), step("b")
        self.assertEqual(screen([a, a, b])["before_interruption"], 1)
        self.assertEqual(screen([b, a, a, b])["later_different"], 0)
        self.assertEqual(screen([a, a, step("submit_patch")])["later_non_submit"], 0)
        for suffix in ([step("a", result='{"budget_warning": 1}'), b], [step("b", size=30)]):
            counts = screen([a, a] + suffix)
            self.assertEqual(counts["later_non_submit"], 1)
            self.assertEqual(counts["before_interruption"], 0)

    def test_episode_and_trace_counts(self):
        a = step("a")
        counts = screen([a] * 5 + [step("b", author="analyzer")] + [a] * 5 + [step("b")] * 3)
        self.assertEqual(counts["hit_3"], 1)
        self.assertEqual(counts["runs_3"], 2)
        self.assertEqual(counts["runs_10"], 1)
