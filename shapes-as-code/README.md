# Treat Your SHACL Shapes Like Code: Tests That Must Always Fail

Working files for the Medium article **[Treat Your SHACL Shapes Like Code: Tests That Must Always Fail](https://medium.com/@cloudpankaj/treat-your-shacl-shapes-like-code-tests-that-must-always-fail-1d38963c4e02?sk=7790e837286f6ea782b7ceefdb3ce8ec)**.

A small test suite that proves a SHACL shapes file still catches the data it is meant to catch, and runs on every pull request.

## How the suite fits together

```mermaid
flowchart LR
    S["shapes/published_statistic.ttl<br/>the rules"] --> C["check_shapes.py"]
    V["vocab.ttl"] --> C
    MF["tests/must_fail/*.ttl<br/>+ .expected messages"] --> C
    MP["tests/must_pass/*.ttl"] --> C
    C --> R{"Does every case's<br/>messages match?"}
    R -- "Yes" --> OK["Exit 0<br/>shapes still catch what they should"]
    R -- "No" --> FAIL["Exit 1<br/>CI fails the pull request"]
```

## Run it

```
pip install -r requirements.txt
python check_shapes.py
```

Expected output:

```
Shapes version: 95ead471a86c
PASS must_fail/also-internal
PASS must_fail/missing-date
PASS must_fail/missing-url
PASS must_fail/monthly-missing-date
PASS must_fail/two-dates
PASS must_pass/complete-monthly
PASS must_pass/complete
7 of 7 tests passed
```

## See it catch a regression

```
python check_shapes.py --shapes examples/loosened_shapes.ttl   # a rule was deleted
python check_shapes.py --without-vocab                         # the vocabulary was not loaded
```

Each run fails the test that guards the broken rule and exits with code 1, which fails a CI build.

## Layout

| Path | What it is |
|---|---|
| `shapes/published_statistic.ttl` | The shapes under test |
| `vocab.ttl` | Monthly spending summary is a kind of published statistic |
| `tests/must_fail/*.ttl` | Known-bad records. Each has a `.expected` file with the exact violation messages it must produce |
| `tests/must_pass/*.ttl` | Known-good records that must produce no violations |
| `examples/loosened_shapes.ttl` | The same shapes with one rule removed, for the demo |
| `check_shapes.py` | Runs every test, prints a shapes version hash, exits 1 on any failure |

The GitHub Actions workflow lives at `.github/workflows/shacl-shapes.yml` in the repository root.

Tested with pySHACL 0.40.1. Related: [OntologyOps](https://github.com/cloudbadal007/ontologyops) for the wider ontology pipeline.

## License

MIT
