import unittest
from audit import summarize


def row(**kwargs):
    return dict(dict(case="a", variant="A", promised=True, expected="lookup",
                     called=None, result=None, verified=False), **kwargs)


class Audit(unittest.TestCase):
    def test_promise_is_not_execution(self):
        self.assertEqual(summarize([row()])["A"]["announced_only"], 1)

    def test_silence_is_still_a_miss(self):
        stats = summarize([row(promised=False)])["A"]
        self.assertEqual((stats["announced_only"], stats["missed"], stats["verified"]), (0, 1, 0))

    def test_wrong_tool(self):
        stats = summarize([row(called="other", result="ok")])["A"]
        self.assertEqual((stats["wrong_tool"], stats["verified"]), (1, 0))

    def test_receipt_required(self):
        rows = [row(case=str(i), called="lookup", result=r, verified=v)
                for i, (r, v) in enumerate([(None, False), ("error", False),
                                             ("ok", False), ("ok", True)])]
        self.assertEqual(summarize(rows)["A"], dict(total=4, missed=0, announced_only=0,
            wrong_tool=0, no_result=1, failed=1, unverified=1, verified=1))

    def test_invalid_evidence(self):
        for entry in [row(verified=True), row(result="ok"), row(verified=1), row(called=""),
                      row(called="other", result="ok", verified=True), row(promised="no"),
                      row(called="lookup", result="error", verified=True), row(extra=1)]:
            with self.assertRaises(ValueError):
                summarize([entry])

    def test_comparable_cases(self):
        for entries in [[], [row(), row()], [row(), row(case="b", variant="B")],
                        [row(), row(variant="B", expected="other")]]:
            with self.assertRaises(ValueError):
                summarize(entries)

    def test_matched_pair(self):
        self.assertEqual(set(summarize([row(), row(variant="B")])), {"A", "B"})
