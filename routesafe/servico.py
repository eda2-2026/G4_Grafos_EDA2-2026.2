from statistics import median
from time import perf_counter_ns

from .grafo import Grafo, chave_aresta
from .bfs import bfs, reconstruir_caminho
from .dfs import dfs, componentes_conectados


def comparar_buscas(grafo, origem, destino, bloqueios):
    def executar_bfs():
        dados = bfs(grafo, origem, bloqueios)
        return dados['reachable'], reconstruir_caminho(dados['parents'], destino)

    def executar_dfs():
        pais = {}
        ordem = dfs(grafo, origem, bloqueios, pais=pais)
        return ordem, reconstruir_caminho(pais, destino)

    funcoes = {'bfs': executar_bfs, 'dfs': executar_dfs}
    resultados = {}
    tempos = {nome: [] for nome in funcoes}
    repeticoes = 100
    rodadas = 7

    for nome, executar in funcoes.items():
        ordem, caminho = executar()
        resultados[nome] = {
            'path': caminho,
            'segments': len(caminho) - 1 if caminho else None,
            'visited': len(ordem),
            'order': ordem
        }

    for rodada in range(rodadas):
        nomes = ('bfs', 'dfs') if rodada % 2 == 0 else ('dfs', 'bfs')
        for nome in nomes:
            executar = funcoes[nome]
            inicio = perf_counter_ns()
            for _ in range(repeticoes):
                executar()
            tempos[nome].append((perf_counter_ns() - inicio) / repeticoes / 1000)

    for nome in funcoes:
        resultados[nome]['time_us'] = median(tempos[nome])

    return resultados


def simular(rede, origem, destino, vias_bloqueadas):
    grafo = Grafo.de_rede(rede)
    hospitais = [n['id'] for n in rede['nodes'] if n['type'] == 'hospital']
    if destino != 'auto' and destino not in hospitais:
        raise ValueError('Selecione um hospital válido')
    if not isinstance(vias_bloqueadas, list):
        raise ValueError('Bloqueios devem ser uma lista')
    bloqueios = set()
    for via in vias_bloqueadas:
        if not isinstance(via, list) or len(via) != 2 or not all(isinstance(v, str) for v in via):
            raise ValueError('Via inválida')
        a, b = via
        if a not in grafo.adj or b not in grafo.adj[a]:
            raise ValueError('Via inexistente')
        bloqueios.add(chave_aresta(a, b))
    acesso = bfs(grafo, origem, bloqueios)
    acessiveis = [h for h in hospitais if h in acesso['levels']]
    if destino == 'auto':
        destino = min(acessiveis, key=lambda h: (acesso['levels'][h], h)) if acessiveis else None
    caminho = reconstruir_caminho(acesso['parents'], destino)
    comparacao = comparar_buscas(grafo, origem, destino, bloqueios)
    componentes = componentes_conectados(grafo, bloqueios)
    return {**acesso, 'path': caminho, 'segments': len(caminho)-1 if caminho else None,
            'destination': destino, 'dfs_order': comparacao['dfs']['order'], 'comparison': comparacao,
            'components': componentes, 'hospitals': acessiveis, 'blocked_count': len(bloqueios)}
