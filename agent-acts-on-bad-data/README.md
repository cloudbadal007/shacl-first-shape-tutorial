# Ontology, Knowledge Graph or Semantic Layer? None of Them Stops Your AI Agent Acting on Bad Data

Working files for the Medium article of the same name: [Ontology, Knowledge Graph or Semantic Layer? None of Them Stops Your AI Agent Acting on Bad Data](https://medium.com/@cloudpankaj/ontology-knowledge-graph-or-semantic-layer-none-of-them-stops-your-ai-agent-acting-on-bad-data-3a437c15fa64?sk=19e690bd421f8a53ff0141514bc7dcfd)

Five purchase orders, all from suppliers marked "approved". A graph query returns all five as fine to act on. A SHACL check finds that four of them should not be approved.

## Run it

```
pip install -r requirements.txt
python ask_graph.py    # what a knowledge-graph query returns
python validate.py     # what a validation check finds
python test_outputs.py # confirms both outputs still match the article
python test_rules.py   # each of the three rules, one small order at a time
```

## Where the check fits

```mermaid
flowchart LR
    D["data.ttl<br/>suppliers, contracts,<br/>5 purchase orders"] --> G{"ask_graph.py<br/>supplier approved?"}
    D --> V{"validate.py<br/>SHACL check"}
    S["shapes.ttl<br/>3 policy rules"] --> V
    G --> GR["All 5 orders<br/>look fine"]
    V --> VR["4 of 5 orders<br/>fail, with a reason"]
    VR --> A["Agent acts only<br/>on po-101"]
```

The graph answers the question it is asked ("is the supplier approved?"). It never checks contract dates or spending limits because nothing asked it to. The SHACL check tests the same data against the actual policy and reports what fails, before the agent is allowed to act.

## Which file is which layer

| Layer | File | What it holds |
|---|---|---|
| **Ontology** | `vocab.ttl` | The kinds of things (`Supplier`, `Contract`, `PurchaseOrder`), how they relate (`hasContract`, `supplier`), and the rule that an order has exactly one supplier — written as OWL, not loaded by either script. See the note at the top of the file for why that one restriction is also why an OWL reasoner would not catch po-105 the way SHACL does. |
| **Knowledge graph** | `data.ttl` | The ontology's classes and properties filled in with real suppliers, contracts and five purchase orders — the graph `ask_graph.py` queries. |
| **Validation (SHACL)** | `shapes.ttl` | The three policy rules `validate.py` checks `data.ttl` against. |
| **Semantic layer** | — | Not a file here; the article's `approved_spend` metric is illustrative only. |

## Files

| File | What it is |
|---|---|
| `data.ttl` | Suppliers, contracts and five purchase orders (fictional) |
| `vocab.ttl` | The ontology: the classes, relations and the "exactly one supplier" rule, for reference — not loaded by any script in this folder |
| `shapes.ttl` | Three rules: exactly one supplier, a contract in force on the order date, and the amount within the contract limit |
| `ask_graph.py` | The query an agent might run: orders whose supplier is approved |
| `validate.py` | The SHACL check before the agent acts |
| `test_outputs.py` | Confirms both scripts print exactly what the article shows |
| `test_rules.py` | Each of the three rules on its own, including the boundary cases (a contract ending exactly on the order date, an amount exactly at the limit) and a known gap: an order with no `orderDate` is not checked at all |

Tested with pySHACL 0.40.1.

## License

MIT
