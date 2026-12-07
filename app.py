import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from routesafe.servico import simular

BASE = Path(__file__).resolve().parent
REDE = json.loads((BASE / 'data/rede.json').read_text(encoding='utf-8'))


class Handler(BaseHTTPRequestHandler):
    def enviar(self, status, data, tipo):
        self.send_response(status)
        self.send_header('Content-Type', tipo)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def json(self, status, obj):
        self.enviar(status, json.dumps(obj, ensure_ascii=False).encode(), 'application/json; charset=utf-8')

    def do_GET(self):
        if self.path == '/api/rede':
            return self.json(200, REDE)
        arquivos = {'/': ('index.html', 'text/html'), '/style.css': ('style.css', 'text/css'),
                    '/app.js': ('app.js', 'text/javascript')}
        if self.path not in arquivos:
            return self.json(404, {'error': 'Recurso não encontrado'})
        nome, tipo = arquivos[self.path]
        self.enviar(200, (BASE / 'static' / nome).read_bytes(), tipo + '; charset=utf-8')

    def do_POST(self):
        if self.path != '/api/rota':
            return self.json(404, {'error': 'Recurso não encontrado'})
        try:
            tamanho = int(self.headers.get('Content-Length', '0'))
            if not 0 < tamanho <= 16384:
                raise ValueError('Tamanho da requisição inválido')
            dados = json.loads(self.rfile.read(tamanho))
            if not isinstance(dados, dict):
                raise ValueError('Corpo inválido')
            origem = dados['origin']
            destino = dados['destination']
            if not isinstance(origem, str) or not isinstance(destino, str):
                raise ValueError('Origem ou destino inválido')
            self.json(200, simular(REDE, origem, destino, dados.get('blocked', [])))
        except (ValueError, KeyError, TypeError) as e:
            self.json(400, {'error': str(e)})


if __name__ == '__main__':
    with ThreadingHTTPServer(('127.0.0.1', 8000), Handler) as servidor:
        print('RouteSafe disponível em http://127.0.0.1:8000 (Ctrl+C para sair)')
        servidor.serve_forever()
