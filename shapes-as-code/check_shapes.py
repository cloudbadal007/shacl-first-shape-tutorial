"""Run must-fail and must-pass tests against a SHACL shapes file.

Usage:
    python check_shapes.py
    python check_shapes.py --shapes examples/loosened_shapes.ttl
    python check_shapes.py --without-vocab
"""
import argparse
import hashlib
import sys
from pathlib import Path

from pyshacl import validate
from rdflib import Graph
from rdflib.compare import to_canonical_graph
from rdflib.namespace import SH

HERE = Path(__file__).parent


def shapes_version(shapes):
    """A short hash of the rules themselves, not of the file's formatting."""
    lines = sorted(to_canonical_graph(shapes).serialize(format="nt").splitlines())
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()[:12]


def messages(data, shapes, vocab):
    _, report, _ = validate(data, shacl_graph=shapes, ont_graph=vocab)
    return {str(m) for m in report.objects(None, SH.resultMessage)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--shapes", default="shapes/published_statistic.ttl")
    parser.add_argument("--without-vocab", action="store_true")
    args = parser.parse_args()

    shapes = Graph().parse(HERE / args.shapes)
    vocab = None if args.without_vocab else Graph().parse(HERE / "vocab.ttl")
    print("Shapes version:", shapes_version(shapes))

    failures = 0
    cases = sorted((HERE / "tests" / "must_fail").glob("*.ttl"))
    for case in cases:
        expected = set(case.with_suffix(".expected").read_text().strip().splitlines())
        got = messages(Graph().parse(case), shapes, vocab)
        if got == expected:
            print(f"PASS must_fail/{case.stem}")
        else:
            failures += 1
            print(f"FAIL must_fail/{case.stem}: expected {sorted(expected)}, got {sorted(got) or 'no violations'}")

    good = sorted((HERE / "tests" / "must_pass").glob("*.ttl"))
    for case in good:
        got = messages(Graph().parse(case), shapes, vocab)
        if not got:
            print(f"PASS must_pass/{case.stem}")
        else:
            failures += 1
            print(f"FAIL must_pass/{case.stem}: unexpected {sorted(got)}")

    total = len(cases) + len(good)
    print(f"{total - failures} of {total} tests passed")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
