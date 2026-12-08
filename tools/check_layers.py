"""Layer checker for the MVVM layout.

Usage (from the repository root):
    python tools/check_layers.py src

Rule: each layer may import only from the layers listed in ALLOWED.
Imports within the same layer are always fine. Files outside the layer
folders (for example src/main.py or src/theme.py) are not checked.
Exit code is 0 when there are no violations, 1 otherwise.
"""

import ast
import sys
from pathlib import Path

ALLOWED = {
    "views": {"viewmodels"},
    "viewmodels": {"data", "services"},
    "data": set(),
    "services": set(),
}


def layer_of(module: str, package: str) -> str | None:
    parts = module.split(".")
    if parts[0] == package:  # "src.views.home" or "app.views.home"
        parts = parts[1:]
    return parts[0] if parts and parts[0] in ALLOWED else None


def imported_modules(path: Path, root: Path):
    """Yield (line number, dotted module name) for every import in a file."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    here = list(path.relative_to(root).parent.parts)  # e.g. ["views"]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0:
                if node.module:
                    yield node.lineno, node.module
                continue
            base = here[: max(len(here) - (node.level - 1), 0)]
            if node.module:
                yield node.lineno, ".".join(base + [node.module])
            else:  # "from . import something"
                for alias in node.names:
                    yield node.lineno, ".".join(base + [alias.name])


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python tools/check_layers.py <source folder>")
        return 2
    root = Path(argv[1]).resolve()
    package = root.name
    violations = []
    checked = 0

    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root)
        own = rel.parts[0] if rel.parts[0] in ALLOWED else None
        if own is None:
            continue
        checked += 1
        for lineno, module in imported_modules(path, root):
            target = layer_of(module, package)
            if target and target != own and target not in ALLOWED[own]:
                violations.append((rel.as_posix(), lineno, own, target, module))

    print(f"Layer check: {checked} files in layers {sorted(ALLOWED)}")
    for name, layers in ALLOWED.items():
        print(f"  {name} may import: {sorted(layers) or 'nothing from other layers'}")
    if violations:
        print(f"\nFAIL: {len(violations)} violation(s)")
        for rel, lineno, own, target, module in violations:
            print(f"  {rel}:{lineno}  {own} -> {target}  (import {module})")
        return 1
    print("\nPASS: no layer violations")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))