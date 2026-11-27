"""Выбор источника данных для обхода графа."""

from .graph import build_graph, read_test_repository, test_loader
from .maven import MavenRepository


def load_graph(config):
    """Построить граф из Maven или локального JSON."""
    if config.test:
        source = read_test_repository(config.repo)
        loader = test_loader(source)
    else:
        loader = MavenRepository(config.repo).dependencies
    return build_graph(config.package, loader, config.filter)
