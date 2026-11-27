"""Запуск четвёртого этапа."""

import sys

from .application import load_routes
from .graph import read_test_repository
from .config import parse_config
from .reverse import maven_dependents, reverse_dependencies


def main(arguments=None):
    """Вывести обратные зависимости и вернуть код завершения."""
    try:
        config = parse_config(arguments)
        packages = find_dependents(config)
        print("\n".join(packages) or "Обратных зависимостей нет")
        return 0
    except (ValueError, OSError, RecursionError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1


def find_dependents(config):
    """Искать во всём JSON или в графе указанного пакета Maven."""
    if config.test:
        graph = read_test_repository(config.repo)
        return reverse_dependencies(graph, config.package, config.filter)
    if config.root is None:
        raise ValueError("Для Maven укажите --root с координатами пакета")
    routes = load_routes(config, start=config.root)
    return maven_dependents(routes, config.package)


if __name__ == "__main__":
    sys.exit(main())
