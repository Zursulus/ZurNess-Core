"""Read one JSON object per line and write one decision per line."""
import json
import sys

from . import decide


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return result


def reject_constant(value):
    raise ValueError(value)


def main():
    for line in sys.stdin.buffer:
        try:
            record = json.loads(line.decode("utf-8"), object_pairs_hook=unique_object,
                                parse_constant=reject_constant)
        except (ValueError, RecursionError):
            record = None
        print(json.dumps(decide(record)), flush=True)


if __name__ == "__main__":
    main()
