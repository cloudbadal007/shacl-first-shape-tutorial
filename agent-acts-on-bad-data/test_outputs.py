"""Check that both scripts print exactly the output shown in the article."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
CASES = [("ask_graph.py", "expected_graph.txt"), ("validate.py", "expected_validation.txt")]


def test_outputs_match_article():
    for script, expected in CASES:
        got = subprocess.run([sys.executable, script], cwd=HERE, capture_output=True,
                             text=True, check=True).stdout.strip()
        assert got == (HERE / expected).read_text().strip(), f"{script} output changed:\n{got}"


if __name__ == "__main__":
    test_outputs_match_article()
    print(f"All {len(CASES)} outputs match the article.")
