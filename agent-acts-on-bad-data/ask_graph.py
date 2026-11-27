from rdflib import Graph

graph = Graph().parse("data.ttl")

query = """
PREFIX ex: <http://example.org/>
SELECT ?order ?supplier WHERE {
    ?order a ex:PurchaseOrder ; ex:supplier ?supplier .
    ?supplier ex:status "approved" .
}
"""

print("Orders with an approved supplier (what the graph returns):")
rows = sorted(f"- {o.split('/')[-1]} -> {s.split('/')[-1]}" for o, s in graph.query(query))
print("\n".join(rows))
