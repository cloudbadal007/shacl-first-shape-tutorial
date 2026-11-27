from pyshacl import validate
from rdflib import Graph
from rdflib.namespace import SH

data = Graph().parse("data.ttl")
shapes = Graph().parse("shapes.ttl")

conforms, report, _ = validate(data, shacl_graph=shapes)

print("Safe to act on all orders:", conforms)
problems = set()
for result in report.subjects(SH.resultMessage, None):
    order = report.value(result, SH.focusNode).split("/")[-1]
    problems.add(f"- {order}: {report.value(result, SH.resultMessage)}")
print("\n".join(sorted(problems)))
