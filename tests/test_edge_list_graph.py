import pytest
from data_structures.edge_list_graph import EdgeListGraph


def test_empty():
    g = EdgeListGraph()
    assert g.vertex_count() == 0
    assert g.edge_count() == 0
    assert g.vertices() == []
    assert g.edges() == []
    assert g.directed is False


def test_add_vertex():
    g = EdgeListGraph()
    g.add_vertex("a")
    g.add_vertex("a")
    assert g.vertices() == ["a"]
    assert g.has_vertex("a")
    assert not g.has_vertex("b")


def test_add_edge_adds_vertices():
    g = EdgeListGraph()
    g.add_edge("a", "b")
    assert g.vertices() == ["a", "b"]
    assert g.edges() == [("a", "b", None)]
    assert g.edge_count() == 1


def test_undirected_edge_is_symmetric():
    g = EdgeListGraph()
    g.add_edge(1, 2)
    assert g.has_edge(1, 2)
    assert g.has_edge(2, 1)
    g.add_edge(2, 1)
    assert g.edge_count() == 1


def test_directed_edge_is_not_symmetric():
    g = EdgeListGraph(directed=True)
    g.add_edge(1, 2)
    assert g.has_edge(1, 2)
    assert not g.has_edge(2, 1)
    g.add_edge(2, 1)
    assert g.edge_count() == 2


def test_weight_and_update():
    g = EdgeListGraph()
    g.add_edge("a", "b", 5)
    assert g.weight("a", "b") == 5
    assert g.weight("b", "a") == 5
    g.add_edge("b", "a", 7)
    assert g.edge_count() == 1
    assert g.weight("a", "b") == 7
    with pytest.raises(KeyError):
        g.weight("a", "z")


def test_self_loop():
    g = EdgeListGraph()
    g.add_edge("a", "a")
    assert g.has_edge("a", "a")
    assert g.neighbors("a") == ["a"]


def test_remove_edge():
    g = EdgeListGraph()
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    g.remove_edge(2, 1)
    assert not g.has_edge(1, 2)
    assert g.edge_count() == 1
    assert g.vertex_count() == 3
    with pytest.raises(KeyError):
        g.remove_edge(1, 2)


def test_remove_vertex():
    g = EdgeListGraph()
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    g.add_edge(3, 1)
    g.remove_vertex(2)
    assert g.vertices() == [1, 3]
    assert g.edges() == [(3, 1, None)]
    with pytest.raises(KeyError):
        g.remove_vertex(2)


def test_neighbors_undirected():
    g = EdgeListGraph()
    g.add_edge(1, 2)
    g.add_edge(3, 1)
    assert sorted(g.neighbors(1)) == [2, 3]
    assert g.neighbors(2) == [1]


def test_neighbors_directed():
    g = EdgeListGraph(directed=True)
    g.add_edge(1, 2)
    g.add_edge(3, 1)
    assert g.neighbors(1) == [2]
    assert g.neighbors(2) == []


def test_neighbors_unknown_vertex():
    with pytest.raises(KeyError):
        EdgeListGraph().neighbors(1)


def test_edges_returns_copy():
    g = EdgeListGraph()
    g.add_edge(1, 2)
    g.edges().clear()
    assert g.edge_count() == 1


def test_to_dot_undirected():
    g = EdgeListGraph()
    g.add_edge("a", "b")
    g.add_edge("b", "c", 3)
    g.add_vertex("d")
    assert g.to_dot() == (
        'graph "G" {\n'
        '    "d";\n'
        '    "a" -- "b";\n'
        '    "b" -- "c" [label="3"];\n'
        '}\n'
    )


def test_to_dot_directed():
    g = EdgeListGraph(directed=True)
    g.add_edge(1, 2)
    assert g.to_dot("Test") == (
        'digraph "Test" {\n'
        '    "1" -> "2";\n'
        '}\n'
    )


def test_to_dot_empty():
    assert EdgeListGraph().to_dot() == 'graph "G" {\n}\n'


def test_to_dot_escapes_quotes():
    g = EdgeListGraph()
    g.add_edge('a"b', "c")
    assert '"a\\"b" -- "c";' in g.to_dot()


def test_save_dot(tmp_path):
    g = EdgeListGraph()
    g.add_edge("a", "b")
    path = tmp_path / "graph.dot"
    g.save_dot(path)
    assert path.read_text(encoding="utf-8") == g.to_dot()


def test_save_and_load_roundtrip(tmp_path):
    g = EdgeListGraph(directed=True)
    g.add_edge("a", "b", 2)
    g.add_edge("b", "c", 1.5)
    g.add_edge("c", "a")
    g.add_vertex("lonely")
    path = tmp_path / "graph.txt"
    g.save(path)
    loaded = EdgeListGraph.load(path)
    assert loaded.directed is True
    assert sorted(loaded.vertices()) == sorted(g.vertices())
    assert sorted(loaded.edges(), key=str) == sorted(g.edges(), key=str)


def test_save_file_format(tmp_path):
    g = EdgeListGraph()
    g.add_edge("a", "b", 4)
    g.add_vertex("c")
    path = tmp_path / "graph.txt"
    g.save(path)
    assert path.read_text(encoding="utf-8") == "undirected\nc\na b 4\n"


def test_load_from_text(tmp_path):
    path = tmp_path / "graph.txt"
    path.write_text("directed\n\n1 2\n2 3 10\nx\n", encoding="utf-8")
    g = EdgeListGraph.load(path)
    assert g.directed is True
    assert g.edges() == [("1", "2", None), ("2", "3", 10)]
    assert g.has_vertex("x")


def test_load_invalid_header(tmp_path):
    path = tmp_path / "graph.txt"
    path.write_text("1 2\n", encoding="utf-8")
    with pytest.raises(ValueError):
        EdgeListGraph.load(path)


def test_load_empty_file(tmp_path):
    path = tmp_path / "graph.txt"
    path.write_text("", encoding="utf-8")
    with pytest.raises(ValueError):
        EdgeListGraph.load(path)


def test_load_invalid_line(tmp_path):
    path = tmp_path / "graph.txt"
    path.write_text("undirected\n1 2 3 4\n", encoding="utf-8")
    with pytest.raises(ValueError):
        EdgeListGraph.load(path)


def test_save_rejects_vertex_with_space(tmp_path):
    g = EdgeListGraph()
    g.add_vertex("a b")
    with pytest.raises(ValueError):
        g.save(tmp_path / "graph.txt")
