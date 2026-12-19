"""Generate narrow, reviewable migrations for Python keyword changes."""

import ast, difflib, keyword
from pathlib import Path


def compare_api(old: str, new: str) -> dict[str, object]:
    """Diff top-level Python function signatures. Inspect possible keyword renames before approval."""

    def signatures(src):
        result = {}
        for node in ast.parse(src).body:
            if isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef)
            ) and not node.name.startswith("_"):
                result[node.name] = ast.unparse(node.args)
        return result

    a, b = signatures(old), signatures(new)
    return dict(
        removed=sorted(a.keys() - b.keys()),
        added=sorted(b.keys() - a.keys()),
        changed={
            n: dict(before=a[n], after=b[n])
            for n in sorted(a.keys() & b.keys())
            if a[n] != b[n]
        },
    )


def migrate(source: str, qualified: str, old: str, new: str) -> dict[str, object]:
    """Preview an approved keyword rename on direct calls through an imported module alias."""
    module, func = qualified.rsplit(".", 1)
    if old == new or not all(
        x.isidentifier() and not keyword.iskeyword(x) for x in [old, new, func]
    ):
        raise ValueError("Invalid rename")
    tree = ast.parse(source)
    aliases = set()
    for n in tree.body:
        if isinstance(n, ast.Import):
            for x in n.names:
                if x.name == module and (x.asname or "." not in module):
                    aliases.add(x.asname or module)
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            aliases.discard(n.id)
        if isinstance(n, ast.arg):
            aliases.discard(n.arg)
        if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            aliases.discard(n.name)
        if isinstance(n, ast.ImportFrom):
            for x in n.names:
                aliases.discard(x.asname or x.name)
        if isinstance(n, ast.Import):
            for x in n.names:
                if x.name != module:
                    aliases.discard(x.asname or x.name.split(".")[0])
    lines = source.encode().splitlines(keepends=True)
    edits = []
    blocked = []
    for call in ast.walk(tree):
        if not isinstance(call, ast.Call):
            continue
        f = call.func
        if not (
            isinstance(f, ast.Attribute)
            and f.attr == func
            and isinstance(f.value, ast.Name)
            and f.value.id in aliases
        ):
            continue
        for arg in call.keywords:
            if arg.arg != old:
                continue
            if any(x.arg in (None, new) for x in call.keywords):
                blocked.append(arg.lineno)
            else:
                edits.append((arg.lineno - 1, arg.col_offset))
    for row, col in sorted(edits, reverse=True):
        line = lines[row]
        if not line[col:].startswith(old.encode()):
            raise ValueError("Unexpected source position")
        lines[row] = line[:col] + new.encode() + line[col + len(old.encode()) :]
    updated = b"".join(lines).decode()
    ast.parse(updated)
    return dict(
        source=updated,
        edits=len(edits),
        blocked=blocked,
        aliases=sorted(aliases),
        diff="".join(
            difflib.unified_diff(
                source.splitlines(True),
                updated.splitlines(True),
                "before.py",
                "after.py",
            )
        ),
    )


def main(args):
    if len(args) == 3 and args[0] == "diff":
        return compare_api(*(Path(x).read_text() for x in args[1:]))
    if len(args) not in (5, 6) or args[0] != "rename":
        raise ValueError(
            "diff OLD.py NEW.py | rename INPUT.py MODULE.FUNC OLD NEW [OUTPUT.py]"
        )
    result = migrate(Path(args[1]).read_text(), *args[2:5])
    if len(args) == 6:
        if result["blocked"] or not result["edits"]:
            raise ValueError("Resolve blocked calls or check the import first")
        with Path(args[5]).open("x") as out:
            out.write(result["source"])
    return result


TOOLS = [compare_api, migrate]
