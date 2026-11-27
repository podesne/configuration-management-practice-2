"""Проверки обратных зависимостей."""

import contextlib
import io
import unittest
from unittest.mock import patch

from src.main import main
from src.reverse import reverse_dependencies


class ReverseTests(unittest.TestCase):
    """Проверить прямые, косвенные связи, циклы и фильтр."""

    def test_reverse_bfs(self):
        """Обход возвращает потребителей по уровням без повторов."""
        graph = {'A': [], 'B': ['A'], 'C': ['A'],
                 'D': ['B', 'C'], 'E': ['D']}
        self.assertEqual(reverse_dependencies(graph, 'A'),
                         ['B', 'C', 'D', 'E'])

    def test_cycles_and_self(self):
        """Исходная вершина не входит в ответ даже при цикле."""
        self.assertEqual(reverse_dependencies({'A': ['A']}, 'A'), [])
        graph = {'A': ['B'], 'B': ['A'], 'C': ['B']}
        self.assertEqual(reverse_dependencies(graph, 'A'), ['B', 'C'])

    def test_filter(self):
        """Фильтр исключает потребителей и недоступные через них вершины."""
        graph = {'A': [], 'B': ['A'], 'C': ['B']}
        self.assertEqual(reverse_dependencies(graph, 'A', 'B'), [])

    def test_no_reverse(self):
        """Отсутствие потребителей даёт пустой список."""
        self.assertEqual(reverse_dependencies({'A': []}, 'A'), [])


    def test_maven_reverse_from_root(self):
        """Поиск учитывает POM потребителя, заданного корнем графа."""
        xml = (
            b"<project><dependencies><dependency><groupId>demo</groupId>"
            b"<artifactId>child</artifactId><version>1</version>"
            b"</dependency></dependencies></project>"
        )
        with patch("src.maven.download_pom",
                   side_effect=[xml, b"<project />"]):
            with contextlib.redirect_stdout(io.StringIO()) as output:
                code = main(["--package", "demo:child:1", "--root",
                             "demo:parent:1", "--repo", "https://example.org"])
        self.assertEqual(code, 0)
        self.assertEqual(output.getvalue(), "demo:parent:1\n")

    def test_maven_reverse_requires_root(self):
        """Без области поиска программа сообщает, что ввести."""
        with contextlib.redirect_stderr(io.StringIO()) as output:
            code = main(["--package", "demo:child:1"])
        self.assertEqual(code, 1)
        self.assertIn("--root", output.getvalue())
