def _quote(value):
    text = str(value).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{text}"'


def _parse_weight(token):
    try:
        return int(token)
    except ValueError:
        return float(token)


class EdgeListGraph:
    def __init__(self, directed=False):
        self._directed = directed
        self._vertices = {}
        self._edges = []

    @property
    def directed(self):
        return self._directed

    def __repr__(self):
        return f"EdgeListGraph(directed={self._directed}, edges={self._edges})"

    def _find(self, u, v):
        for i, (a, b, _) in enumerate(self._edges):
            if a == u and b == v:
                return i
            if not self._directed and a == v and b == u:
                return i
        return -1

    def vertex_count(self):
        return len(self._vertices)

    def edge_count(self):
        return len(self._edges)

    def vertices(self):
        return list(self._vertices)

    def edges(self):
        return list(self._edges)

    def has_vertex(self, v):
        return v in self._vertices

    def has_edge(self, u, v):
        return self._find(u, v) != -1

    def weight(self, u, v):
        i = self._find(u, v)
        if i == -1:
            raise KeyError((u, v))
        return self._edges[i][2]

    def add_vertex(self, v):
        self._vertices[v] = None

    def add_edge(self, u, v, weight=None):
        self.add_vertex(u)
        self.add_vertex(v)
        i = self._find(u, v)
        if i == -1:
            self._edges.append((u, v, weight))
        else:
            a, b, _ = self._edges[i]
            self._edges[i] = (a, b, weight)

    def remove_edge(self, u, v):
        i = self._find(u, v)
        if i == -1:
            raise KeyError((u, v))
        del self._edges[i]

    def remove_vertex(self, v):
        if v not in self._vertices:
            raise KeyError(v)
        self._edges = [e for e in self._edges if e[0] != v and e[1] != v]
        del self._vertices[v]

    def neighbors(self, v):
        if v not in self._vertices:
            raise KeyError(v)
        result = []
        for a, b, _ in self._edges:
            if a == v:
                result.append(b)
            elif not self._directed and b == v:
                result.append(a)
        return result

    def to_dot(self, name="G"):
        kind = "digraph" if self._directed else "graph"
        arrow = "->" if self._directed else "--"
        lines = [f"{kind} {_quote(name)} {{"]
        connected = set()
        for a, b, _ in self._edges:
            connected.add(a)
            connected.add(b)
        for v in self._vertices:
            if v not in connected:
                lines.append(f"    {_quote(v)};")
        for a, b, w in self._edges:
            line = f"    {_quote(a)} {arrow} {_quote(b)}"
            if w is not None:
                line += f" [label={_quote(w)}]"
            lines.append(line + ";")
        lines.append("}")
        return "\n".join(lines) + "\n"

    def save_dot(self, path, name="G"):
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.to_dot(name))

    def save(self, path):
        for token in list(self._vertices):
            text = str(token)
            if not text or any(ch.isspace() for ch in text):
                raise ValueError(f"vertex {token!r} cannot be saved to a file")
        connected = set()
        for a, b, _ in self._edges:
            connected.add(a)
            connected.add(b)
        lines = ["directed" if self._directed else "undirected"]
        for v in self._vertices:
            if v not in connected:
                lines.append(str(v))
        for a, b, w in self._edges:
            line = f"{a} {b}"
            if w is not None:
                line += f" {w}"
            lines.append(line)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]
        if not lines or lines[0] not in ("directed", "undirected"):
            raise ValueError("first line must be 'directed' or 'undirected'")
        graph = cls(directed=lines[0] == "directed")
        for line in lines[1:]:
            parts = line.split()
            if len(parts) == 1:
                graph.add_vertex(parts[0])
            elif len(parts) == 2:
                graph.add_edge(parts[0], parts[1])
            elif len(parts) == 3:
                graph.add_edge(parts[0], parts[1], _parse_weight(parts[2]))
            else:
                raise ValueError(f"invalid line: {line!r}")
        return graph
