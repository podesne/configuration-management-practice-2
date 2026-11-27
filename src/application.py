"""Выбор источника данных для обхода графа."""

from .graph import build_routes, read_test_repository, test_loader
from .maven import MavenRepository


def load_routes(config, start=None):
    """Загрузить связи и исключения из JSON или Maven."""
    if config.test:
        source = read_test_repository(config.repo)
        loader = test_loader(source)
    else:
        loader = MavenRepository(config.repo).dependencies
    return build_routes(start or config.package, loader, config.filter)
