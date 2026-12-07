import unittest
from routesafe.grafo import Grafo, chave_aresta
from routesafe.bfs import bfs, reconstruir_caminho


class TestBFS(unittest.TestCase):
    def setUp(self):
        self.g = Grafo('ABCDE')
        for a,b in [('A','B'),('A','C'),('C','D'),('D','B')]:
            self.g.adicionar_aresta(a,b)

    def test_visita_sem_repeticao(self):
        r = bfs(self.g,'A')
        self.assertEqual(r['reachable'],['A','B','C','D'])

    def test_niveis_por_arestas(self):
        self.assertEqual(bfs(self.g,'A')['levels'],{'A':0,'B':1,'C':1,'D':2})

    def test_origem_isolada(self):
        self.assertEqual(bfs(self.g,'E')['reachable'],['E'])

    def test_bloqueios(self):
        r = bfs(self.g,'A',{chave_aresta('A','B'),chave_aresta('A','C')})
        self.assertEqual(r['reachable'],['A'])

    def test_origem_invalida(self):
        with self.assertRaises(ValueError):
            bfs(self.g,'Z')

    def test_reconstrucao(self):
        pais = bfs(self.g,'A')['parents']
        self.assertEqual(reconstruir_caminho(pais,'D'), ['A','B','D'])
        self.assertEqual(reconstruir_caminho(pais,'E'), [])
        self.assertEqual(reconstruir_caminho(pais,'A'), ['A'])
