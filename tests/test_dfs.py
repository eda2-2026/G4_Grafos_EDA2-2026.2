import unittest
from routesafe.grafo import Grafo, chave_aresta
from routesafe.dfs import dfs, componentes_conectados


class TestDFS(unittest.TestCase):
    def setUp(self):
        self.g = Grafo('ABCDE')
        for a, b in [('A','B'),('A','C'),('B','D'),('D','C')]:
            self.g.adicionar_aresta(a,b)

    def test_ordem_e_ciclo(self):
        self.assertEqual(dfs(self.g,'A'),['A','B','D','C'])

    def test_componentes(self):
        self.assertEqual(componentes_conectados(self.g),[['A','B','D','C'],['E']])

    def test_isolamento(self):
        bloqueios = {chave_aresta('A','B'),chave_aresta('A','C')}
        self.assertEqual(dfs(self.g,'A',bloqueios),['A'])
        self.assertEqual(len(componentes_conectados(self.g,bloqueios)),3)

    def test_aresta_bidirecional_sem_duplicacao(self):
        self.g.adicionar_aresta('B','A')
        self.assertEqual(list(self.g.vizinhos('B')),['A','D'])

    def test_aresta_invalida(self):
        with self.assertRaises(ValueError):
            self.g.adicionar_aresta('A','Z')

    def test_origem_invalida(self):
        with self.assertRaises(ValueError):
            dfs(self.g,'Z')