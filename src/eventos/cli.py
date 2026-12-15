"""CLI do ARA 543 — Eventos."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import (DEMO_REFERENCIA, carregar_json, demo_evento, distribuir_mesas,
                   grafico_svg, ler_convidados_csv, resumo)
from .server import PORTA, servir


def _brl(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def imprimir_resumo(ev, referencia=DEMO_REFERENCIA):
    r = resumo(ev, referencia)
    print(f"{ev.nome}")
    print(f"  {ev.data} · {ev.local} · faltam {r['dias_para_o_evento']} dias (referência {referencia})")
    print(f"  convites {r['convites']}: {r['confirmados']} confirmados "
          f"({r['pessoas_confirmadas']} pessoas), {r['pendentes']} pendentes "
          f"({r['pessoas_pendentes']} pessoas), {r['recusados']} recusados")
    print(f"  taxa de resposta {r['taxa_resposta_pct']}% · mesas de 8: {r['mesas_necessarias']}"
          f" (se todos confirmarem: {r['mesas_se_todos_confirmarem']})")
    print(f"  fornecedores: custo {_brl(r['custo_total'])}, pago {_brl(r['pago'])}, "
          f"restante {_brl(r['restante'])}")
    if r["orcamento"]:
        print(f"  orçamento {_brl(r['orcamento'])} · saldo {_brl(r['saldo_orcamento'])}")
    if r["custo_por_pessoa"]:
        print(f"  custo por pessoa confirmada: {_brl(r['custo_por_pessoa'])}")
    print(f"  tarefas {r['tarefas_feitas']}/{r['tarefas_total']} ({r['tarefas_pct']}%)")
    for nome, mesa in distribuir_mesas(ev).items():
        print(f"  {nome} ({mesa['pessoas']} pessoas): {', '.join(mesa['convidados'])}")
    for alerta in r["alertas"]:
        print(f"  ⚠ {alerta}")
    return r


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="ara543", description="ARA 543 Eventos — festas, listas e fornecedores, local e privado.")
    p.add_argument("--version", action="version", version=f"ara543 {__version__}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    g = sub.add_parser("grafico", help="gera assets/grafico.svg (ou o arquivo dado)")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help=f"sobe a interface em 127.0.0.1:{PORTA}")
    s.add_argument("--port", type=int, default=PORTA)
    a = sub.add_parser("analisar", help="analisa um evento em JSON (veja exemplo/)")
    a.add_argument("arquivo")
    c = sub.add_parser("convidados", help="lê lista de presença em CSV e resume")
    c.add_argument("arquivo")
    args = p.parse_args(argv)

    if args.comando in (None, "demo"):
        imprimir_resumo(demo_evento())
    elif args.comando == "grafico":
        Path(args.arquivo).parent.mkdir(parents=True, exist_ok=True)
        Path(args.arquivo).write_text(grafico_svg(), encoding="utf-8")
        print(f"gráfico escrito em {args.arquivo}")
    elif args.comando == "serve":
        servir(args.port)
    elif args.comando == "analisar":
        imprimir_resumo(carregar_json(Path(args.arquivo).read_text(encoding="utf-8")))
    elif args.comando == "convidados":
        convidados = ler_convidados_csv(Path(args.arquivo).read_text(encoding="utf-8"))
        ev = demo_evento()
        ev.convidados = convidados
        ev.fornecedores, ev.tarefas = [], []
        imprimir_resumo(ev)
    return 0


if __name__ == "__main__":
    sys.exit(main())
