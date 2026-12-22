"""Compare a fictional editorial policy with a proposed rewrite. Never publish."""
import argparse
import json
import sys

LIMIT = 1024
SAMPLE = {"requirement": "either", "editor": True, "legal": False}
# Start with the smallest counterexample an editor can act on.
CASES = ((True, False), (False, True), (True, True), (False, False))


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate field")
    return result


def read_candidate(stream):
    raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("oversize input")
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    if not isinstance(obj, dict) or obj.keys() != SAMPLE.keys():
        raise ValueError("unexpected fields")
    if obj["requirement"] not in ("both", "either"):
        raise ValueError("unknown rule")
    if any(type(obj[k]) is not bool for k in ("editor", "legal")):
        raise ValueError("votes must be booleans")
    return obj


def outcomes(requirement, editor, legal):
    original = editor and legal
    rewrite = all((editor, legal)) if requirement == "both" else any((editor, legal))
    return ("Ready" if original else "Wait", "Ready" if rewrite else "Wait")


def compare(requirement, editor, legal):
    before, after = outcomes(requirement, editor, legal)
    differences = []
    for a, b in CASES:
        old, new = outcomes(requirement, a, b)
        if old != new:
            differences.append((a, b, old, new))
    print(f"Current votes: {before} -> {after}")
    if not differences:
        print("Match: all 4 cases agree.")
        return 0
    print(f"Reject: {len(differences)} of 4 cases differ.")
    a, b, old, new = differences[0]
    print("Example where the rules disagree:")
    print(f"  Editor: {'yes' if a else 'pending'}")
    print(f"  Legal: {'yes' if b else 'pending'}")
    print(f"  Original: {old} | Rewrite: {new}")
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--sample", action="store_true", help="print the sample JSON")
    mode.add_argument("--audit", action="store_true", help="read one proposal from stdin")
    args = parser.parse_args()
    if args.sample:
        print(json.dumps(SAMPLE))
        return 0
    if args.audit:
        try:
            proposal = read_candidate(sys.stdin.buffer)
        except (OSError, ValueError, RecursionError):
            print("INVALID: expected one bounded proposal. See README.md.", file=sys.stderr)
            return 2
        return compare(**proposal)
    print("Original: both | Rewrite: either")
    return compare(**SAMPLE)


if __name__ == "__main__":
    sys.exit(main())
