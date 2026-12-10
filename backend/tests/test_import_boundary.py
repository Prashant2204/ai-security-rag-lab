"""Keep offline evaluation and orchestration imports outside the serving package."""

import ast
from pathlib import Path

import pytest


FORBIDDEN = {"evaluation", "langgraph"}
APP = Path(__file__).resolve().parents[1] / "app"


def prohibited_imports(root):
    violations = []
    for path in sorted(root.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_bytes(), filename=str(path))):
            if isinstance(node, ast.Import):
                names = [name.name for name in node.names]
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                names = [f"{module}.{name.name}".lstrip(".") for name in node.names]
            else:
                continue
            for name in names:
                if name.removeprefix("backend.").split(".", 1)[0] in FORBIDDEN:
                    violations.append(f"{path.relative_to(root)}:{node.lineno}: {name}")
    return violations


def test_serving_does_not_import_offline_evaluation_or_langgraph():
    assert prohibited_imports(APP) == []


@pytest.mark.parametrize(("source", "expected"), [
    ("from evaluation import judge", "evaluation.judge"),
    ("import langgraph.graph as graph", "langgraph.graph"),
    ("from backend import evaluation", "backend.evaluation"),
])
def test_import_check_rejects_deliberate_violations(tmp_path, source, expected):
    fixture = tmp_path / "nested"
    fixture.mkdir()
    (fixture / "handler.py").write_text(f"def handler():\n    {source}\n")
    assert prohibited_imports(tmp_path) == [f"nested/handler.py:2: {expected}"]
