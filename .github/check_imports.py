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
sdk_root = Path("sdk/python")
for root in (Path("quickstart"), sdk_root):
    for path in sorted(root.rglob("*.py")):
        tree = ast.parse(path.read_bytes(), filename=str(path))
        import_dir = sdk_root if root == sdk_root else path.parent
        for line, module in imports(tree):
            name = module.split(".", 1)[0]
            if name not in allowed and not is_local(import_dir, name):
                errors.append(f"{path}:{line}: unexpected dependency '{name}'")

if errors:
    sys.exit("\n".join(errors))
