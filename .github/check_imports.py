"""Check static imports against the requests-only setup without running examples."""

import ast
import sys
from pathlib import Path


def imports(tree):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom) and not node.level:
            yield node.lineno, node.module


def is_local(directory, name):
    return (directory / f"{name}.py").is_file() or (directory / name / "__init__.py").is_file()


allowed = sys.stdlib_module_names | {"requests"}
errors = []
for root in (Path("quickstart"), Path("sdk/python")):
    for path in sorted(root.rglob("*.py")):
        tree = ast.parse(path.read_bytes(), filename=str(path))
        for line, module in imports(tree):
            name = module.split(".", 1)[0]
            if name not in allowed and not is_local(root, name):
                errors.append(f"{path}:{line}: unexpected dependency '{name}'")

if errors:
    sys.exit("\n".join(errors))
