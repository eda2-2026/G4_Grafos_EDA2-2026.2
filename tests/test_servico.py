import unittest
import json
from pathlib import Path
from routesafe.servico import simular

REDE = json.loads((Path(__file__).resolve().parents[1]/'data/rede.json').read_text(encoding='utf-8'))


class TestServico(unittest.TestCase):
    def test_hospital_mais_proximo(self):
        r = simular(REDE,'A','auto',[])
        self.assertEqual(r['destination'],'C')
        self.assertEqual(r['path'],['A','B','C'])
        self.assertEqual(r['segments'],2)
        self.assertEqual(len(r['reachable']),9)

    def test_interdicao_altera_rota(self):
        r = simular(REDE,'A','auto',[['B','C']])
        self.assertEqual(r['destination'],'F')
        self.assertEqual(r['segments'],3)

    def test_destino_especifico(self):
        self.assertEqual(simular(REDE,'A','C',[])['path'],['A','B','C'])

    def test_sem_hospital_alcancavel(self):
        r = simular(REDE,'A','auto',[['A','B'],['A','D']])
        self.assertEqual(r['hospitals'],[])
        self.assertIsNone(r['destination'])
        self.assertIsNone(r['segments'])

    def test_destino_invalido(self):
        with self.assertRaises(ValueError):
            simular(REDE,'A','D',[])

    def test_via_inexistente(self):
        with self.assertRaises(ValueError):
            simular(REDE,'A','auto',[['A','F']])

    def test_bloqueio_duplicado(self):
        r = simular(REDE,'A','auto',[['E','F'],['F','E']])
        self.assertEqual(r['blocked_count'],1)

    def test_componentes_apos_bloqueio(self):
        r = simular(REDE,'A','auto',[['A','B'],['A','D']])
        self.assertEqual(len(r['components']),2)
        self.assertEqual(r['dfs_order'],['A'])

    def test_hospital_selecionado_isolado(self):
        r = simular(REDE,'A','C',[['B','C'],['C','F']])
        self.assertEqual(r['path'],[])
        self.assertIsNone(r['segments'])
        self.assertEqual(r['destination'],'C')

    def test_comparacao_mesmo_destino_e_bloqueio(self):
        r = simular(REDE, 'A', 'auto', [['B', 'C']])
        b, d = r['comparison']['bfs'], r['comparison']['dfs']
        self.assertEqual(r['destination'], 'F')
        self.assertEqual(b['path'], ['A', 'B', 'E', 'F'])
        self.assertEqual(d['path'], ['A', 'B', 'E', 'D', 'G', 'H', 'I', 'F'])
        self.assertEqual((b['segments'], d['segments']), (3, 7))
        self.assertEqual(b['visited'], d['visited'])
        self.assertEqual(set(b['order']), set(d['order']))
        self.assertGreaterEqual(b['time_us'], 0)
        self.assertGreaterEqual(d['time_us'], 0)

    def test_comparacao_sem_caminho(self):
        r = simular(REDE, 'A', 'auto', [['A', 'B'], ['A', 'D']])
        for algoritmo in ('bfs', 'dfs'):
            dados = r['comparison'][algoritmo]
            self.assertEqual(dados['path'], [])
            self.assertIsNone(dados['segments'])
            self.assertEqual(dados['visited'], 1)

    def test_comparacao_origem_no_destino(self):
        r = simular(REDE, 'C', 'C', [])
        for algoritmo in ('bfs', 'dfs'):
            self.assertEqual(r['comparison'][algoritmo]['path'], ['C'])
            self.assertEqual(r['comparison'][algoritmo]['segments'], 0)

    def test_comparacao_todos_os_destinos(self):
        for origem in ('A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I'):
            for destino in ('C', 'F'):
                r = simular(REDE, origem, destino, [['B', 'C']])
                b, d = r['comparison']['bfs'], r['comparison']['dfs']
                self.assertLessEqual(b['segments'], d['segments'])
                self.assertEqual(b['path'][0], origem)
                self.assertEqual(d['path'][-1], destino)
                self.assertEqual(set(b['order']), set(d['order']))
