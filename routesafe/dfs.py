def dfs(grafo, origem, bloqueios=(), visitados=None, pais=None):
    if origem not in grafo.adj:
        raise ValueError('Origem inválida')
    if visitados is None:
        visitados = set()
    if origem in visitados:
        return []
    ordem = [origem]
    if pais is not None:
        pais[origem] = None
    visitados.add(origem)
    pilha = [(origem, iter(grafo.vizinhos(origem, bloqueios)))]
    while pilha:
        atual, vizinhos = pilha[-1]
        vizinho = next(vizinhos, None)
        if vizinho is None:
            pilha.pop()
        elif vizinho not in visitados:
            visitados.add(vizinho)
            ordem.append(vizinho)
            if pais is not None:
                pais[vizinho] = atual
            pilha.append((vizinho, iter(grafo.vizinhos(vizinho, bloqueios))))
    return ordem


def componentes_conectados(grafo, bloqueios=()):
    visitados = set()
    componentes = []
    for vertice in grafo.adj:
        if vertice not in visitados:
            componentes.append(dfs(grafo, vertice, bloqueios, visitados))
    return componentes