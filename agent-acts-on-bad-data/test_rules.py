"""Check each rule on its own: one small purchase order at a time.

test_outputs.py checks the article's two outputs end to end. This file checks
that each of the three policy rules in shapes.ttl catches the problem it is
meant to catch, lets good data through, and behaves correctly at its
boundary (an end date or amount exactly on the line).

Run from inside this folder:  python test_rules.py   (or: pytest)
"""
from pathlib import Path

from pyshacl import validate
from rdflib import Graph
from rdflib.namespace import SH

HERE = Path(__file__).parent

PREFIXES = """
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix ex:  <http://example.org/> .
"""

# One supplier, with one contract that covers the order date and a limit
# well above the amount: every rule should pass.
GOOD = """
ex:s a ex:Supplier .
ex:c a ex:Contract ; ex:endDate "2026-12-31"^^xsd:date ; ex:limit 1000 .
ex:s ex:hasContract ex:c .
ex:po a ex:PurchaseOrder ; ex:supplier ex:s ;
    ex:amount 100 ; ex:orderDate "2026-11-20"^^xsd:date .
"""

ONE_SUPPLIER = "A purchase order needs exactly one supplier."
CONTRACT = "The supplier has no contract in force on the order date."
LIMIT = "The order amount exceeds the supplier's contract limit."


def check(turtle):
    """Validate a snippet against shapes.ttl. Return the sorted messages."""
    data = Graph().parse(data=PREFIXES + turtle, format="turtle")
    shapes = Graph().parse(HERE / "shapes.ttl")
    conforms, report, _ = validate(data, shacl_graph=shapes)
    messages = sorted(str(m) for m in report.objects(None, SH.resultMessage))
    assert conforms == (not messages)
    return messages


# Good data passes

def test_a_complete_order_in_contract_and_under_limit_passes():
    assert check(GOOD) == []


def test_a_supplier_with_no_orders_is_not_checked():
    assert check("ex:s a ex:Supplier .") == []


# Rule 1: exactly one supplier

def test_an_order_with_no_supplier_fails():
    assert check(GOOD.replace("ex:supplier ex:s ;", "")) == [ONE_SUPPLIER]


def test_an_order_with_two_suppliers_fails():
    two_good_suppliers = GOOD + """
    ex:t a ex:Supplier ; ex:hasContract ex:c2 .
    ex:c2 a ex:Contract ; ex:endDate "2026-12-31"^^xsd:date ; ex:limit 1000 .
    ex:po ex:supplier ex:t .
    """
    assert check(two_good_suppliers) == [ONE_SUPPLIER]


def test_an_order_with_two_suppliers_where_one_lacks_a_contract_fails_twice():
    # Mirrors po-105 in data.ttl: wrong supplier count, and one of the two
    # suppliers has no contract in force.
    second_supplier_no_contract = GOOD + """
    ex:t a ex:Supplier .
    ex:po ex:supplier ex:t .
    """
    assert check(second_supplier_no_contract) == [ONE_SUPPLIER, CONTRACT]


# Rule 2: a contract in force on the order date

def test_a_supplier_with_no_contract_on_file_fails():
    assert check(GOOD.replace("ex:s ex:hasContract ex:c .", "")) == [CONTRACT]


def test_a_contract_that_ended_before_the_order_date_fails():
    assert check(GOOD.replace('"2026-12-31"^^xsd:date', '"2026-06-30"^^xsd:date')) == [CONTRACT]


def test_a_contract_ending_on_the_order_date_itself_passes():
    # The rule is "end >= date", so the last day of the contract still counts.
    assert check(GOOD.replace('"2026-12-31"^^xsd:date', '"2026-11-20"^^xsd:date')) == []


def test_one_expired_and_one_current_contract_passes():
    # The supplier has two contracts on file; only one needs to be in force.
    second_contract = GOOD + """
    ex:expired a ex:Contract ; ex:endDate "2020-01-01"^^xsd:date ; ex:limit 1000 .
    ex:s ex:hasContract ex:expired .
    """
    assert check(second_contract) == []


# Rule 3: the amount within the contract limit

def test_an_amount_over_the_limit_fails():
    assert check(GOOD.replace("ex:amount 100", "ex:amount 1001")) == [LIMIT]


def test_an_amount_exactly_at_the_limit_passes():
    # The rule is "amount > limit", so an amount equal to the limit is fine.
    assert check(GOOD.replace("ex:amount 100", "ex:amount 1000")) == []


def test_an_order_against_an_already_expired_contract_is_not_also_flagged_for_amount():
    # The limit check only looks at a contract that is in force; once the
    # contract has already expired, that is the only problem reported.
    expired_and_over_limit = GOOD.replace('"2026-12-31"^^xsd:date', '"2026-06-30"^^xsd:date')
    expired_and_over_limit = expired_and_over_limit.replace("ex:amount 100", "ex:amount 1001")
    assert check(expired_and_over_limit) == [CONTRACT]


# A known gap: neither SPARQL rule fires without a date to check against

def test_an_order_with_no_order_date_is_not_checked_for_contract_or_limit():
    # Both SPARQL rules match on $this ex:orderDate ?date. Remove the date
    # and the rule simply has nothing to check, even though the order is
    # otherwise exactly like po-104 (over the limit). This is the same
    # "silent pass" lesson as step-6 in the main tutorial: a validator that
    # finds nothing is not the same as data that is correct.
    no_date = GOOD.replace('ex:orderDate "2026-11-20"^^xsd:date', "")
    no_date = no_date.replace("ex:amount 100", "ex:amount 1001")
    assert check(no_date) == []


# The lesson: finding nothing is not the same as correct data

def test_empty_data_passes_so_always_test_with_a_bad_record():
    assert check("") == []


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for test in tests:
        test()
        print("ok  ", test.__name__[len("test_"):].replace("_", " "))
    print(f"All {len(tests)} rule checks passed.")
