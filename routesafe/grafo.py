def chave_aresta(a, b):
    return tuple(sorted((a, b)))


class Grafo:
    def __init__(self, vertices):
        self.adj = {v: [] for v in vertices}

    def adicionar_aresta(self, a, b):
        if a not in self.adj or b not in self.adj or a == b:
            raise ValueError('Aresta inválida')
        if b not in self.adj[a]:
            self.adj[a].append(b)
            self.adj[b].append(a)

    def vizinhos(self, vertice, bloqueios=()):
        if vertice not in self.adj:
            raise ValueError('Vértice inexistente')
        return (v for v in self.adj[vertice] if chave_aresta(vertice, v) not in bloqueios)

    @classmethod
    def de_rede(cls, rede):
        grafo = cls(n['id'] for n in rede['nodes'])
        for e in rede['edges']:
            grafo.adicionar_aresta(e['a'], e['b'])
        return grafo
