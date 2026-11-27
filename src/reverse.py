"""Обратные зависимости известного графа."""

from .graph import build_graph, filtered, test_loader, visit_level


def reverse_graph(graph, substring=""):
    """Развернуть все связи, предварительно исключив пакеты по фильтру."""
    result = {name: [] for name in graph if not filtered(name, substring)}
    for name, dependencies in graph.items():
        if name not in result:
            continue
        for dependency in dependencies:
            if dependency in result and name not in result[dependency]:
                result[dependency].append(name)
    return result


def reverse_dependencies(graph, start, substring=""):
    """Найти прямые и косвенные обратные зависимости рекурсивным BFS."""
    reverse = reverse_graph(graph, substring)
    visited = build_graph(start, test_loader(reverse), substring)
    return [name for name in visited if name != start]


def maven_dependents(routes, target):
    """Найти потребителей пакета по связям с учётом исключений."""
    reverse = {state: [] for state in routes}
    for state, children in routes.items():
        for child in children:
            reverse[child].append(state)
    starts = [state for state in routes if state[0] == target]
    if not starts:
        raise ValueError(f"Пакет {target} отсутствует в графе --root")
    visited = {}
    visit_level(starts, reverse.__getitem__, visited)
    return list(dict.fromkeys(name for name, _ in visited if name != target))
