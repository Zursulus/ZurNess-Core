import unittest

from examples.agent import run
from examples.scenarios import simulate


class Examples(unittest.TestCase):
    def test_timeout(self):
        self.assertEqual(simulate("timeout", False), ("LIMIT", 3, 2, 0))
        self.assertEqual(simulate("timeout", True), ("RECONCILE", 1, 0, 0))

    def test_failure(self):
        self.assertEqual(simulate("failure", False), ("LIMIT", 3, 0, 0))
        self.assertEqual(simulate("failure", True), ("REPLAN", 2, 0, 0))

    def test_claim(self):
        self.assertEqual(simulate("claim", False), ("DONE", 1, 0, 1))
        self.assertEqual(simulate("claim", True), ("RECONCILE", 1, 0, 0))

    def test_receipts(self):
        receipt = dict(target="report", request="r1", written=True, validated=True)
        for evidence, expected in [
            (None, "RECONCILE"),
            (dict(receipt, request="old"), "RECONCILE"),
            (dict(receipt, validated=False), "CONTINUE"),
            (receipt, "DONE"),
        ]:
            with self.subTest(evidence=evidence):
                result = run(lambda _: "done", lambda _: evidence, "r1")
                self.assertEqual(result["action"], expected)
                self.assertFalse(result["retry"])
