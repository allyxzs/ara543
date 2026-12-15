"""Servidor local do ARA 543 — só 127.0.0.1, só biblioteca padrão."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import DEMO_REFERENCIA, demo_evento, distribuir_mesas, evento_de_dict, evento_para_dict, resumo
from .web import PAGINA

PORTA = 5430


def _payload(ev):
    return {"evento": evento_para_dict(ev), "resumo": resumo(ev, DEMO_REFERENCIA),
            "mesas": distribuir_mesas(ev)}


class Manipulador(BaseHTTPRequestHandler):
    def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
        dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        if self.path == "/":
            self._enviar(200, PAGINA, "text/html; charset=utf-8")
        elif self.path == "/api/health":
            self._enviar(200, json.dumps({"ok": True, "agente": "ara543", "porta": PORTA}))
        elif self.path == "/api/demo":
            self._enviar(200, json.dumps(_payload(demo_evento()), ensure_ascii=False))
        else:
            self._enviar(404, json.dumps({"erro": "rota não encontrada"}))

    def do_POST(self):
        if self.path != "/api/analisar":
            self._enviar(404, json.dumps({"erro": "rota não encontrada"}))
            return
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            ev = evento_de_dict(json.loads(self.rfile.read(tamanho).decode("utf-8")))
            self._enviar(200, json.dumps(_payload(ev), ensure_ascii=False))
        except Exception as e:  # entrada do usuário: responde 400, não derruba
            self._enviar(400, json.dumps({"erro": str(e)}, ensure_ascii=False))

    def log_message(self, *args):
        pass


def criar_servidor(porta: int = PORTA) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta: int = PORTA) -> None:
    servidor = criar_servidor(porta)
    print(f"ARA 543 Eventos em http://127.0.0.1:{porta}/  (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
