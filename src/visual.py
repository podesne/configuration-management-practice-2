"""Mermaid, PNG и ASCII-дерево графа."""

from pathlib import Path
import shutil
import subprocess

RENDER_TIMEOUT = 120


def mermaid_text(graph):
    """Вернуть Mermaid с отдельными идентификаторами и безопасными метками."""
    names = {name: f"n{index}" for index, name in enumerate(graph)}
    lines = ["flowchart TD"]
    for name, identifier in names.items():
        label = name.replace('"', '#quot;').replace('<', '&lt;')
        label = label.replace('>', '&gt;')
        lines.append(f'    {identifier}["{label}"]')
    for name, dependencies in graph.items():
        for dependency in dependencies:
            lines.append(f"    {names[name]} --> {names[dependency]}")
    return "\n".join(lines) + "\n"


def save_image(graph, output):
    """Записать Mermaid и вызвать локальный mmdc для создания PNG."""
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    source = path.with_suffix(".mmd")
    source.write_text(mermaid_text(graph), encoding="utf-8")
    renderer = shutil.which("mmdc")
    if renderer is None:
        raise ValueError("Нужен Mermaid CLI: npm install -g "
                         "@mermaid-js/mermaid-cli")
    command = [renderer, "-i", str(source), "-o", str(path), "-b", "white"]
    try:
        result = subprocess.run(command, capture_output=True, text=True,
                                timeout=RENDER_TIMEOUT, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise ValueError(f"Ошибка запуска Mermaid CLI: {error}") from error
    if result.returncode:
        raise ValueError(f"Ошибка Mermaid CLI: {result.stderr.strip()}")
    if not path.is_file() or not path.read_bytes().startswith(b'\x89PNG\r\n'):
        raise ValueError("Mermaid CLI не создал PNG-файл")
    return source, path


def ascii_tree(graph, start, routes=None):
    """Вывести дерево и сохранить исключения каждой ветви."""
    empty = frozenset()
    if routes is None:
        routes = {(name, empty): [(child, empty) for child in children]
                  for name, children in graph.items()}
    state = (start, empty)
    lines = [start]
    tree_lines(routes, state, "", {start}, {state}, lines)
    return "\n".join(lines)


def tree_lines(routes, state, prefix, path, seen, lines):
    """Добавить ветви дерева с отметками циклов и повторов."""
    children = routes[state]
    for index, child in enumerate(children, start=1):
        name = child[0]
        marker = ""
        if name in path:
            marker = " [цикл]"
        elif child in seen:
            marker = " [повтор]"
        lines.append(prefix + "+-- " + name + marker)
        if not marker:
            seen.add(child)
            continuation = "    " if index == len(children) else "|   "
            tree_lines(routes, child, prefix + continuation, path | {name},
                       seen, lines)
