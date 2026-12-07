from collections import deque


def bfs(grafo, origem, bloqueios=()):
    if origem not in grafo.adj:
        raise ValueError('Origem inválida')
    fila = deque([origem])
    niveis = {origem: 0}
    pais = {origem: None}
    ordem = []
    while fila:
        atual = fila.popleft()
        ordem.append(atual)
        for vizinho in grafo.vizinhos(atual, bloqueios):
            if vizinho not in niveis:
                niveis[vizinho] = niveis[atual] + 1
                pais[vizinho] = atual
                fila.append(vizinho)
    return {'reachable': ordem, 'levels': niveis, 'parents': pais}


def reconstruir_caminho(pais, destino):
    if destino not in pais:
        return []
    caminho = []
    atual = destino
    while atual is not None:
        caminho.append(atual)
        atual = pais[atual]
    return caminho[::-1]
