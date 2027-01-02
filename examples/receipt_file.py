# examples/receipt_file.py
"""Review a local JSON receipt with separately supplied trust evidence."""
import json
import re
import stat
from pathlib import Path

from zurness_core import decide


_REQUEST_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z")


def _valid_request(request):
    return isinstance(request, str) and _REQUEST_RE.fullmatch(request) is not None


def review(request, receipt, target="report", *, trusted_source=False):
    """Review fields only when the caller separately vouches for the source."""
    fields_valid = (
        _valid_request(request)
        and target == "report"
        and isinstance(receipt, dict)
        and receipt.get("target") == target
        and receipt.get("request") == request
        and isinstance(receipt.get("written"), bool)
        and receipt.get("validated") is True
    )
    valid = fields_valid and trusted_source is True
    observed = receipt if isinstance(receipt, dict) else {}
    return decide(dict(
        target=target,
        request=request,
        owner="writer",
        observed_target=observed.get("target"),
        observed_request=observed.get("request"),
        fresh=valid,
        verified=valid,
        effect=observed.get("written") if valid else None,
        complete=valid and observed.get("written") is True,
        failures=0,
        events=[],
    ))


def read_receipt(trusted_directory, request, *, trusted_source=False):
    """Read only a direct regular child of the caller-designated trusted root."""
    if not _valid_request(request) or trusted_source is not True:
        return review(request, None, trusted_source=False)

    try:
        root = Path(trusted_directory).resolve(strict=True)
        if not root.is_dir():
            return review(request, None, trusted_source=False)

        path = root / (request + ".json")
        # Refuse symlinks and non-regular files; resolve and recheck containment.
        if path.is_symlink() or path.resolve(strict=True).parent != root:
            return review(request, None, trusted_source=False)
        if not stat.S_ISREG(path.stat().st_mode):
            return review(request, None, trusted_source=False)
        receipt = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, RuntimeError, UnicodeError, json.JSONDecodeError):
        return review(request, None, trusted_source=False)

    return review(request, receipt, trusted_source=True)


if __name__ == "__main__":
    import sys

    # CLI has no independent trust witness, so it safely reconciles.
    print(read_receipt(sys.argv[1], sys.argv[2])["action"])
