"""Generate the synchronous SDK and tests from the asynchronous source or check it for drift."""

import argparse
import ast
from pathlib import Path

from unasyncd.transformers import TreeTransformer

ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    ROOT / "src/unofficial_whattomine/_async",
    ROOT / "tests/unit/_async",
    ROOT / "tests/integration/_async",
)

# unasyncd needs bare names for class definitions and qualified names for imports.
EXECUTION_CLASSES = {
    ".backend": "Backend",
    "..backend": "Backend",
    ".resources.algorithms": "Algorithms",
    ".resources.asics": "ASICs",
    ".resources.calculations": "Calculations",
    ".resources.coins": "Coins",
    ".resources.custom_asics": "CustomASICs",
    ".resources.custom_gpus": "CustomGPUs",
    ".resources.gpus": "GPUs",
    ".resources.nicehash": "NiceHash",
}
REPLACEMENTS = {
    "unofficial_whattomine.AsyncWhatToMine": "unofficial_whattomine.WhatToMine",
    "AsyncWhatToMine": "WhatToMine",
    **{f"Async{name}": name for name in EXECUTION_CLASSES.values()},
    **{f"{module}.Async{name}": f"{module}.{name}" for module, name in EXECUTION_CLASSES.items()},
    "httpx2.AsyncClient": "httpx2.Client",
    "contextlib.aclosing": "contextlib.closing",
    "aclose": "close",
    "aread": "read",
    "Asynchronous": "Synchronous",
    "asynchronous": "synchronous",
    "an async context": "a sync context",
    ", inside an async function": "",
}


def test_names(source: Path, code: str) -> dict[str, str]:
    """Rename mirrored functions without touching fixture names or payload strings."""
    names = {}
    for node in ast.parse(code).body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if not node.name.startswith("test_"):
            continue
        if not isinstance(node, ast.AsyncFunctionDef) or not node.name.startswith("test_async_"):
            raise ValueError(f"{source}: expected async def test_async_..., got {node.name}")
        names[node.name] = "test_" + node.name.removeprefix("test_async_")
    return names


def render(source: Path) -> str:
    """Transform one module and normalize its header across operating systems."""
    code = source.read_text(encoding="utf-8")
    replacements = REPLACEMENTS.copy()
    if source.name.startswith("test_"):
        replacements.update(test_names(source, code))
    transform = TreeTransformer(
        transform_docstrings=True,
        extra_name_replacements=replacements,
        ruff_fix=True,
        ruff_format=True,
        file_name=str(source),
    )
    header = f"# Generated from {source.relative_to(ROOT).as_posix()}. Do not edit directly.\n"
    return header + transform(code)


def main() -> int:
    """Report stale modules and optionally update the generated tree."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Report differences without writing.")
    args = parser.parse_args()
    expected: dict[Path, Path] = {}
    stale: set[Path] = set()
    for source in SOURCES:
        target = source.with_name("_sync")
        expected.update({target / p.relative_to(source): p for p in source.rglob("*.py")})
        stale.update(set(target.rglob("*.py")) - expected.keys())
    for path in sorted(stale):
        print(f"Orphaned module, remove it after review: {path.relative_to(ROOT)}")

    failed = bool(stale)
    for target, source in sorted(expected.items()):
        output = render(source)
        if target.exists() and target.read_text(encoding="utf-8") == output:
            continue
        if args.check:
            print(f"Out of date: {target.relative_to(ROOT)}")
            failed = True
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(output, encoding="utf-8", newline="\n")
            print(f"Generated {target.relative_to(ROOT)}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
