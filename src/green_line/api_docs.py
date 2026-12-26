"""Deterministic API reference generation from the package source (stdlib AST).

The reference is derived from checked-in source with :mod:`ast` and from the
repository script entry points. It never imports the runtime package or runs a
script. ``scripts/build_api_docs.py --write`` regenerates the committed
reference and ``--check`` fails when the committed reference is stale.
"""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = "green_line"
GENERATED_BY = "scripts/build_api_docs.py --write"


def _public(name: str) -> bool:
    return bool(name) and not name.startswith("_")


def _summary(
    node: ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef,
) -> str:
    doc = ast.get_docstring(node) or ""
    for line in doc.splitlines():
        if line.strip():
            return line.strip()
    return ""


def _cell(value: object) -> str:
    return " ".join(str(value).split()).replace("|", "\\|")


def _format_arguments(args: ast.arguments, *, skip_first: bool = False) -> str:
    positional = [*args.posonlyargs, *args.args]
    defaults: list[ast.expr | None] = [None] * (
        len(positional) - len(args.defaults)
    ) + list(args.defaults)
    parts: list[str] = []
    start = (
        1 if skip_first and positional and positional[0].arg in {"self", "cls"} else 0
    )
    posonly_count = len(args.posonlyargs)
    for index in range(start, len(positional)):
        argument = positional[index]
        part = argument.arg
        if argument.annotation is not None:
            part += ": " + ast.unparse(argument.annotation)
        default = defaults[index]
        if default is not None:
            part += " = " + ast.unparse(default)
        parts.append(part)
        if posonly_count and index == posonly_count - 1 and index < len(positional) - 1:
            parts.append("/")
    if args.vararg is not None:
        part = "*" + args.vararg.arg
        if args.vararg.annotation is not None:
            part += ": " + ast.unparse(args.vararg.annotation)
        parts.append(part)
    elif args.kwonlyargs:
        parts.append("*")
    for argument, default in zip(args.kwonlyargs, args.kw_defaults):
        part = argument.arg
        if argument.annotation is not None:
            part += ": " + ast.unparse(argument.annotation)
        if default is not None:
            part += " = " + ast.unparse(default)
        parts.append(part)
    if args.kwarg is not None:
        part = "**" + args.kwarg.arg
        if args.kwarg.annotation is not None:
            part += ": " + ast.unparse(args.kwarg.annotation)
        parts.append(part)
    return "(" + ", ".join(parts) + ")"


def _decorator_names(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    return [
        decorator.id if isinstance(decorator, ast.Name) else ast.unparse(decorator)
        for decorator in node.decorator_list
    ]


def _signature(
    node: ast.FunctionDef | ast.AsyncFunctionDef, *, method: bool = False
) -> str:
    decorators = _decorator_names(node)
    skip_first = method and "staticmethod" not in decorators
    arguments = _format_arguments(node.args, skip_first=skip_first)
    returns = f" -> {ast.unparse(node.returns)}" if node.returns is not None else ""
    prefix = " ".join(f"@{name}" for name in decorators)
    prefix = f"async {prefix}" if isinstance(node, ast.AsyncFunctionDef) else prefix
    if prefix and not prefix.endswith(" "):
        prefix += " "
    return f"{prefix}{node.name}{arguments}{returns}"


def _class_entry(node: ast.ClassDef) -> dict[str, object]:
    fields: list[str] = []
    methods: list[dict[str, str]] = []
    for statement in node.body:
        if (
            isinstance(statement, ast.AnnAssign)
            and isinstance(statement.target, ast.Name)
            and _public(statement.target.id)
        ):
            fields.append(
                f"`{statement.target.id}: {ast.unparse(statement.annotation)}`"
            )
        elif isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef)) and _public(
            statement.name
        ):
            methods.append(
                {
                    "name": statement.name,
                    "signature": _signature(statement, method=True),
                    "summary": _summary(statement),
                }
            )
    return {
        "name": node.name,
        "bases": [ast.unparse(base) for base in node.bases],
        "summary": _summary(node),
        "fields": fields,
        "methods": sorted(methods, key=lambda item: item["name"]),
    }


def _relative_module(
    module_name: str, is_package: bool, level: int, module: str | None
) -> str:
    parts = module_name.split(".")
    if not is_package:
        parts = parts[:-1]
    for _ in range(level - 1):
        parts = parts[:-1]
    if module:
        parts.extend(module.split("."))
    return ".".join(parts)


def _module_imports(
    tree: ast.Module, module_name: str, is_package: bool
) -> dict[str, tuple[str, str | None]]:
    imports: dict[str, tuple[str, str | None]] = {}
    aliases: dict[str, str] = {}
    for statement in tree.body:
        if isinstance(statement, ast.ImportFrom):
            if statement.level:
                base = _relative_module(
                    module_name, is_package, statement.level, statement.module
                )
            else:
                base = statement.module or ""
            for alias in statement.names:
                local = alias.asname or alias.name
                if statement.module:
                    imports[local] = (base, alias.name)
                else:
                    target = f"{base}.{alias.name}"
                    aliases[local] = target
                    imports[local] = (target, None)
        elif isinstance(statement, ast.Assign):
            for target in statement.targets:
                if (
                    isinstance(target, ast.Name)
                    and isinstance(statement.value, ast.Attribute)
                    and isinstance(statement.value.value, ast.Name)
                ):
                    alias = statement.value.value.id
                    if alias in aliases:
                        imports[target.id] = (
                            aliases[alias],
                            statement.value.attr,
                        )
    return imports


def _module_info(path: Path, root: Path) -> dict[str, object]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    relative = path.relative_to(root / "src" / PACKAGE)
    parts = list(relative.with_suffix("").parts)
    is_package = bool(parts) and parts[-1] == "__init__"
    if is_package:
        parts.pop()
    module_name = ".".join([PACKAGE, *parts])
    functions: list[dict[str, str]] = []
    classes: list[dict[str, object]] = []
    constants: list[str] = []
    definitions: dict[str, tuple[str, str, str]] = {}
    for statement in tree.body:
        if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not _public(statement.name):
                continue
            signature = _signature(statement)
            summary = _summary(statement)
            functions.append(
                {"name": statement.name, "signature": signature, "summary": summary}
            )
            definitions[statement.name] = ("function", signature, summary)
        elif isinstance(statement, ast.ClassDef):
            if not _public(statement.name):
                continue
            entry = _class_entry(statement)
            classes.append(entry)
            definitions[statement.name] = (
                "class",
                f"class {statement.name}",
                str(entry["summary"]),
            )
        elif isinstance(statement, ast.Assign):
            for target in statement.targets:
                if not isinstance(target, ast.Name):
                    continue
                if target.id == "__version__" and isinstance(
                    statement.value, ast.Constant
                ):
                    definitions["__version__"] = (
                        "constant",
                        repr(statement.value.value),
                        "",
                    )
                elif target.id.isupper() and _public(target.id):
                    constants.append(target.id)
                    definitions[target.id] = ("constant", target.id, "")
        elif isinstance(statement, ast.AnnAssign) and isinstance(
            statement.target, ast.Name
        ):
            name = statement.target.id
            if name.isupper() and _public(name):
                constants.append(name)
                definitions[name] = ("constant", name, "")
            elif name == "__version__" and isinstance(statement.value, ast.Constant):
                definitions[name] = ("constant", repr(statement.value.value), "")
    return {
        "name": module_name,
        "path": path.relative_to(root).as_posix(),
        "doc": (ast.get_docstring(tree) or "").strip(),
        "functions": sorted(functions, key=lambda item: item["name"]),
        "classes": sorted(classes, key=lambda item: str(item["name"])),
        "constants": sorted(set(constants)),
        "definitions": definitions,
        "imports": _module_imports(tree, module_name, is_package),
    }


def _module_infos(root: Path) -> list[dict[str, object]]:
    package_root = root / "src" / PACKAGE
    paths = sorted(
        path for path in package_root.rglob("*.py") if "__pycache__" not in path.parts
    )
    return sorted(
        (_module_info(path, root) for path in paths),
        key=lambda item: str(item["name"]),
    )


def _init_exports(root: Path) -> tuple[list[str], list[dict[str, str]]]:
    tree = ast.parse(
        (root / "src" / PACKAGE / "__init__.py").read_text(encoding="utf-8")
    )
    exports: list[str] = []
    for statement in tree.body:
        if isinstance(statement, ast.Assign):
            for target in statement.targets:
                if (
                    isinstance(target, ast.Name)
                    and target.id == "__all__"
                    and isinstance(statement.value, (ast.List, ast.Tuple, ast.Set))
                ):
                    exports = [
                        element.value
                        for element in statement.value.elts
                        if isinstance(element, ast.Constant)
                        and isinstance(element.value, str)
                    ]
    imports = _module_imports(tree, PACKAGE, True)
    resolved: list[dict[str, str]] = []
    for name in exports:
        target = imports.get(name)
        module_name = target[0] if target else PACKAGE
        target_name = target[1] if target and target[1] is not None else name
        resolved.append({"name": name, "module": module_name, "target": target_name})
    return exports, resolved


def _resolve_definition(
    module_name: str,
    target_name: str,
    definitions: dict[tuple[str, str], tuple[str, str, str]],
    by_name: dict[str, dict[str, object]],
    seen: set[tuple[str, str]] | None = None,
) -> tuple[str, str, str] | None:
    key = (module_name, target_name)
    if key in definitions:
        return definitions[key]
    visited = set() if seen is None else seen
    if key in visited:
        return None
    visited.add(key)
    info = by_name.get(module_name)
    if info is None:
        return None
    imports = info["imports"]
    assert isinstance(imports, dict)
    imported = imports.get(target_name)
    if imported is None:
        return None
    next_module, next_name = imported
    return _resolve_definition(
        str(next_module),
        str(next_name if next_name is not None else target_name),
        definitions,
        by_name,
        visited,
    )


def _version(infos: list[dict[str, object]]) -> str:
    for info in infos:
        definitions = info["definitions"]
        assert isinstance(definitions, dict)
        if "__version__" in definitions:
            kind, value, _ = definitions["__version__"]
            if kind == "constant" and value.startswith(("'", '"')):
                return value.strip("'\"")
    return "unknown"


def _script_entries(root: Path) -> list[dict[str, str]]:
    scripts_dir = root / "scripts"
    if not scripts_dir.is_dir():
        return []
    entries: list[dict[str, str]] = []
    for path in sorted(scripts_dir.glob("*.py")):
        summary = _summary(ast.parse(path.read_text(encoding="utf-8")))
        entries.append(
            {
                "path": f"scripts/{path.name}",
                "summary": summary or "Local repository CLI entry point.",
            }
        )
    return entries


def generate_api_docs(root: Path | None = None) -> str:
    """Return the complete deterministic Markdown API reference for *root*."""

    repo = (root or ROOT).resolve()
    infos = _module_infos(repo)
    by_name = {str(info["name"]): info for info in infos}
    definitions: dict[tuple[str, str], tuple[str, str, str]] = {}
    for info in infos:
        module_defs = info["definitions"]
        assert isinstance(module_defs, dict)
        for name, value in module_defs.items():
            definitions[(str(info["name"]), str(name))] = value
    exports, resolved_exports = _init_exports(repo)
    lines: list[str] = [
        f"# API reference — `{PACKAGE}`",
        "",
        f"> Generated by `{GENERATED_BY}` (stdlib AST). Do not edit by hand;",
        "> verify with `scripts/build_api_docs.py --check`.",
        "",
        f"Package version: `{_version(infos)}` · public exports: `{len(exports)}`",
        "",
        "## Public package exports",
        "",
        f"`__all__` in [`src/{PACKAGE}/__init__.py`](../../src/{PACKAGE}/__init__.py)"
        " is the public package surface.",
        "",
        "| Export | Defined in | Kind or signature | Summary |",
        "| --- | --- | --- | --- |",
    ]
    for entry in resolved_exports:
        resolved = _resolve_definition(
            entry["module"], entry["target"], definitions, by_name
        )
        kind, signature, summary = resolved or ("export", entry["target"], "")
        show_signature = kind == "function" or (
            kind == "constant" and signature != entry["target"]
        )
        kind_label = f"`{kind}`: `{signature}`" if show_signature else f"`{kind}`"
        lines.append(
            "| `{}` | `{}` | {} | {} |".format(
                _cell(entry["name"]),
                _cell(entry["module"]),
                _cell(kind_label),
                _cell(summary),
            )
        )
    lines.extend(
        [
            "",
            "## Modules",
            "",
            "| Module | Source | Summary |",
            "| --- | --- | --- |",
        ]
    )
    for info in infos:
        first_line = str(info["doc"]).splitlines()[0] if info["doc"] else ""
        lines.append(
            "| `{}` | `{}` | {} |".format(
                _cell(info["name"]), _cell(info["path"]), _cell(first_line)
            )
        )
    lines.append("")
    for info in infos:
        lines.extend([f"## `{info['name']}`", "", f"Source: `{info['path']}`", ""])
        if info["doc"]:
            lines.extend([str(info["doc"]), ""])
        functions = info["functions"]
        assert isinstance(functions, list)
        if functions:
            lines.extend(
                [
                    "### Functions",
                    "",
                    "| Function | Signature | Summary |",
                    "| --- | --- | --- |",
                ]
            )
            for function in functions:
                lines.append(
                    "| `{}` | `{}` | {} |".format(
                        _cell(function["name"]),
                        _cell(function["signature"]),
                        _cell(function["summary"]),
                    )
                )
            lines.append("")
        classes = info["classes"]
        assert isinstance(classes, list)
        if classes:
            lines.extend(["### Classes", ""])
            for entry in classes:
                bases = entry["bases"]
                assert isinstance(bases, list)
                class_line = f"`class {entry['name']}"
                if bases:
                    class_line += "(" + ", ".join(str(base) for base in bases) + ")"
                class_line += "`"
                lines.extend([f"#### {class_line}", ""])
                if entry["summary"]:
                    lines.extend([str(entry["summary"]), ""])
                fields = entry["fields"]
                assert isinstance(fields, list)
                if fields:
                    lines.extend(
                        ["Fields: " + ", ".join(str(field) for field in fields), ""]
                    )
                methods = entry["methods"]
                assert isinstance(methods, list)
                if methods:
                    lines.extend(
                        ["| Method | Signature | Summary |", "| --- | --- | --- |"]
                    )
                    for method in methods:
                        lines.append(
                            "| `{}` | `{}` | {} |".format(
                                _cell(method["name"]),
                                _cell(method["signature"]),
                                _cell(method["summary"]),
                            )
                        )
                    lines.append("")
        constants = info["constants"]
        assert isinstance(constants, list)
        if constants:
            lines.extend(
                [
                    "Constants: "
                    + ", ".join(f"`{constant}`" for constant in constants),
                    "",
                ]
            )
    entries = _script_entries(repo)
    if entries:
        lines.extend(
            [
                "## Scripts and CLI entry points",
                "",
                "Thin repository entry points under `scripts/`. Each command runs from",
                "the repository root; see the [script inventory](../../scripts/README.md).",
                "",
                "| Script | Purpose |",
                "| --- | --- |",
            ]
        )
        for entry in entries:
            lines.append(
                "| `{}` | {} |".format(_cell(entry["path"]), _cell(entry["summary"]))
            )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_api_docs(root: Path | None = None, *, path: Path | None = None) -> Path:
    """Write the generated API reference and return the written path."""

    repo = (root or ROOT).resolve()
    target = path or repo / "docs" / "api" / "index.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(generate_api_docs(repo), encoding="utf-8")
    return target


def api_docs_current(root: Path | None = None, *, path: Path | None = None) -> bool:
    """Return whether the committed API reference matches generated output."""

    repo = (root or ROOT).resolve()
    target = path or repo / "docs" / "api" / "index.md"
    return target.is_file() and target.read_text(encoding="utf-8") == generate_api_docs(
        repo
    )
