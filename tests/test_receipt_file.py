# tests/test_receipt_file.py
import json
import tempfile
import unittest
from pathlib import Path

from examples.receipt_file import read_receipt, review


class ReceiptFileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "receipts"
        self.root.mkdir()

    def write_receipt(self, request, data):
        (self.root / (request + ".json")).write_text(
            json.dumps(data), encoding="utf-8"
        )

    def good_receipt(self, request="r1"):
        return {
            "target": "report",
            "request": request,
            "written": True,
            "validated": True,
        }

    def test_valid_receipt_with_explicit_trust_is_done(self):
        self.write_receipt("r1", self.good_receipt())
        self.assertEqual(
            read_receipt(self.root, "r1", trusted_source=True)["action"],
            "DONE",
        )

    def test_missing_or_malformed_receipt_reconciles(self):
        self.assertEqual(
            read_receipt(self.root, "missing", trusted_source=True)["action"],
            "RECONCILE",
        )
        (self.root / "bad.json").write_text("{", encoding="utf-8")
        self.assertEqual(
            read_receipt(self.root, "bad", trusted_source=True)["action"],
            "RECONCILE",
        )

    def test_untrusted_source_reconciles(self):
        self.write_receipt("r1", self.good_receipt())
        self.assertEqual(read_receipt(self.root, "r1")["action"], "RECONCILE")
        self.assertEqual(
            review("r1", self.good_receipt(), trusted_source=False)["action"],
            "RECONCILE",
        )

    def test_invalid_identifiers_are_rejected_before_read(self):
        for request in ("", "../r1", "r/1", "r1.json", ".hidden", "x" * 65, 7):
            with self.subTest(request=request):
                self.assertEqual(
                    read_receipt(self.root, request, trusted_source=True)[
                        "action"
                    ],
                    "RECONCILE",
                )

    def test_path_outside_root_is_rejected(self):
        outside = Path(self.temp.name) / "outside.json"
        outside.write_text(json.dumps(self.good_receipt()), encoding="utf-8")
        (self.root / "r1.json").symlink_to(outside)
        self.assertEqual(
            read_receipt(self.root, "r1", trusted_source=True)["action"],
            "RECONCILE",
        )

    def test_wrong_request_or_target_reconciles_even_with_trust(self):
        self.assertEqual(
            review("r1", self.good_receipt("r2"), trusted_source=True)[
                "action"
            ],
            "RECONCILE",
        )
        wrong_target = self.good_receipt()
        wrong_target["target"] = "other"
        self.assertEqual(
            review("r1", wrong_target, trusted_source=True)["action"],
            "RECONCILE",
        )


if __name__ == "__main__":
    unittest.main()
