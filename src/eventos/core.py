"""Núcleo do ARA 543 — Eventos.

Organização local de festas e encontros: lista de presença (RSVP),
fornecedores e orçamento, tarefas com prazo e alertas práticos.
Tudo determinístico, só biblioteca padrão, nenhum dado sai da máquina.
"""
from __future__ import annotations

import csv
import io
import json
import math
from dataclasses import dataclass, field
from datetime import date

STATUS = ("confirmado", "pendente", "recusado")
LUGARES_POR_MESA = 8


@dataclass
class Convidado:
    nome: str
    status: str = "pendente"
    acompanhantes: int = 0
    mesa: str = ""

    def __post_init__(self):
        if self.status not in STATUS:
            raise ValueError(f"status inválido: {self.status!r} (use {', '.join(STATUS)})")
        if self.acompanhantes < 0:
            raise ValueError("acompanhantes não pode ser negativo")
        if not self.nome.strip():
            raise ValueError("convidado sem nome")

    @property
    def pessoas(self) -> int:
        return 1 + self.acompanhantes


@dataclass
class Fornecedor:
    nome: str
    servico: str
    custo: float
    pago: float = 0.0
    contrato: bool = False

    def __post_init__(self):
        if self.custo < 0 or self.pago < 0:
            raise ValueError("custo/pago não pode ser negativo")
        if self.pago > self.custo:
            raise ValueError(f"{self.nome}: pago maior que o custo")

    @property
    def restante(self) -> float:
        return round(self.custo - self.pago, 2)


@dataclass
class Tarefa:
    titulo: str
    dias_antes: int
    feita: bool = False


@dataclass
class Evento:
    nome: str
    data: str  # ISO AAAA-MM-DD
    local: str = ""
    orcamento: float = 0.0
    convidados: list = field(default_factory=list)
    fornecedores: list = field(default_factory=list)
    tarefas: list = field(default_factory=list)

    @property
    def dia(self) -> date:
        return date.fromisoformat(self.data)


def resumo(ev: Evento, referencia: date | None = None) -> dict:
    """Calcula presença, mesas, orçamento, tarefas e alertas do evento."""
    por_status = {s: [c for c in ev.convidados if c.status == s] for s in STATUS}
    pessoas = {s: sum(c.pessoas for c in lista) for s, lista in por_status.items()}
    total_convites = len(ev.convidados)
    respondidos = len(por_status["confirmado"]) + len(por_status["recusado"])
    custo = round(sum(f.custo for f in ev.fornecedores), 2)
    pago = round(sum(f.pago for f in ev.fornecedores), 2)
    feitas = sum(1 for t in ev.tarefas if t.feita)
    mesas = math.ceil(pessoas["confirmado"] / LUGARES_POR_MESA) if pessoas["confirmado"] else 0
    # Se todos os pendentes confirmarem, quantas mesas a mais?
    mesas_max = math.ceil((pessoas["confirmado"] + pessoas["pendente"]) / LUGARES_POR_MESA) \
        if (pessoas["confirmado"] + pessoas["pendente"]) else 0

    alertas = []
    if ev.orcamento and custo > ev.orcamento:
        alertas.append(f"orçamento estourado em R$ {custo - ev.orcamento:,.2f}")
    for f in ev.fornecedores:
        if not f.contrato:
            alertas.append(f"fornecedor sem contrato: {f.nome} ({f.servico})")
        if f.restante > 0 and f.pago == 0:
            alertas.append(f"nada pago ainda: {f.nome} (R$ {f.restante:,.2f})")
    if referencia is not None:
        faltam = (ev.dia - referencia).days
        for t in ev.tarefas:
            if not t.feita and faltam <= t.dias_antes:
                alertas.append(f"tarefa no prazo ou vencida: {t.titulo} "
                               f"(era {t.dias_antes} dia(s) antes; faltam {faltam})")
        if pessoas["pendente"] and faltam <= 7:
            alertas.append(f"{len(por_status['pendente'])} convite(s) sem resposta "
                           f"a {faltam} dia(s) do evento")
    else:
        faltam = None

    return {
        "evento": ev.nome, "data": ev.data, "local": ev.local,
        "dias_para_o_evento": faltam,
        "convites": total_convites,
        "confirmados": len(por_status["confirmado"]),
        "pendentes": len(por_status["pendente"]),
        "recusados": len(por_status["recusado"]),
        "pessoas_confirmadas": pessoas["confirmado"],
        "pessoas_pendentes": pessoas["pendente"],
        "taxa_resposta_pct": round(100 * respondidos / total_convites, 1) if total_convites else 0.0,
        "mesas_necessarias": mesas,
        "mesas_se_todos_confirmarem": mesas_max,
        "custo_total": custo, "pago": pago, "restante": round(custo - pago, 2),
        "orcamento": ev.orcamento,
        "saldo_orcamento": round(ev.orcamento - custo, 2) if ev.orcamento else None,
        "custo_por_pessoa": round(custo / pessoas["confirmado"], 2) if pessoas["confirmado"] else None,
        "tarefas_total": len(ev.tarefas), "tarefas_feitas": feitas,
        "tarefas_pct": round(100 * feitas / len(ev.tarefas), 1) if ev.tarefas else 0.0,
        "alertas": alertas,
    }


def evento_de_dict(d: dict) -> Evento:
    return Evento(
        nome=d["nome"], data=d["data"], local=d.get("local", ""),
        orcamento=float(d.get("orcamento", 0)),
        convidados=[Convidado(**c) for c in d.get("convidados", [])],
        fornecedores=[Fornecedor(**f) for f in d.get("fornecedores", [])],
        tarefas=[Tarefa(**t) for t in d.get("tarefas", [])],
    )


def evento_para_dict(ev: Evento) -> dict:
    return {
        "nome": ev.nome, "data": ev.data, "local": ev.local, "orcamento": ev.orcamento,
        "convidados": [vars(c) for c in ev.convidados],
        "fornecedores": [vars(f) for f in ev.fornecedores],
        "tarefas": [vars(t) for t in ev.tarefas],
    }


def ler_convidados_csv(texto: str) -> list:
    """CSV com cabeçalho nome,status,acompanhantes[,mesa]."""
    linhas = [l for l in texto.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    leitor = csv.DictReader(io.StringIO("\n".join(linhas)))
    convidados = []
    for i, linha in enumerate(leitor, start=2):
        try:
            convidados.append(Convidado(
                nome=(linha.get("nome") or "").strip(),
                status=(linha.get("status") or "pendente").strip().lower(),
                acompanhantes=int(linha.get("acompanhantes") or 0),
                mesa=(linha.get("mesa") or "").strip(),
            ))
        except (ValueError, TypeError) as e:
            raise ValueError(f"linha {i} do CSV: {e}") from e
    return convidados


def distribuir_mesas(ev: Evento, lugares: int = LUGARES_POR_MESA) -> dict:
    """Distribui confirmados (com acompanhantes juntos) em mesas numeradas.

    Guloso por ordem da lista: cada grupo vai para a primeira mesa onde cabe;
    se nenhuma cabe, abre mesa nova. Determinístico.
    """
    mesas: list[list[str]] = []
    ocupacao: list[int] = []
    for c in ev.convidados:
        if c.status != "confirmado":
            continue
        for i in range(len(mesas)):
            if ocupacao[i] + c.pessoas <= lugares:
                mesas[i].append(c.nome)
                ocupacao[i] += c.pessoas
                break
        else:
            mesas.append([c.nome])
            ocupacao.append(c.pessoas)
    return {f"Mesa {i + 1}": {"convidados": m, "pessoas": ocupacao[i]}
            for i, m in enumerate(mesas)}


def demo_evento() -> Evento:
    """Evento fixo da demonstração (determinístico, offline)."""
    conv = [
        ("Ana Beatriz", "confirmado", 1), ("Carlos Mota", "confirmado", 1),
        ("Dona Rita", "confirmado", 0), ("Felipe Prado", "confirmado", 2),
        ("Gabi Nunes", "confirmado", 0), ("Heitor Sales", "confirmado", 1),
        ("Iara Fontoura", "confirmado", 0), ("João Pedro", "confirmado", 1),
        ("Karina Leal", "confirmado", 0), ("Lucas Vieira", "confirmado", 0),
        ("Marina Duarte", "confirmado", 1), ("Otávio Reis", "confirmado", 0),
        ("Paula Mendes", "pendente", 1), ("Rafael Costa", "pendente", 0),
        ("Sofia Almeida", "pendente", 1), ("Tomás Ribeiro", "pendente", 0),
        ("Úrsula Prado", "recusado", 0), ("Vitor Hugo", "recusado", 1),
    ]
    return Evento(
        nome="Aniversário da Lia — 30 anos", data="2026-12-20",
        local="Salão Girassol, Rua das Hortênsias, 120", orcamento=8000.0,
        convidados=[Convidado(n, s, a) for n, s, a in conv],
        fornecedores=[
            Fornecedor("Buffet Sabor & Festa", "buffet completo", 4200, 2100, True),
            Fornecedor("Doce Encanto", "bolo e doces", 650, 650, True),
            Fornecedor("Foto Lume", "fotografia", 1800, 600, True),
            Fornecedor("DJ Rafa Som", "som e iluminação", 900, 0, False),
            Fornecedor("Flora Decora", "decoração", 1100, 550, True),
        ],
        tarefas=[
            Tarefa("Fechar o salão", 60, True), Tarefa("Enviar convites", 30, True),
            Tarefa("Contratar buffet", 45, True), Tarefa("Provar o bolo", 21, True),
            Tarefa("Montar playlist", 14, True), Tarefa("Confirmar pendentes", 7, False),
            Tarefa("Imprimir lista de mesas", 2, False), Tarefa("Pagar fornecedores", 1, False),
        ],
    )


DEMO_REFERENCIA = date(2026, 12, 15)


def grafico_svg(ev: Evento | None = None) -> str:
    """Gráfico SVG determinístico gerado pelo próprio código."""
    ev = ev or demo_evento()
    r = resumo(ev, DEMO_REFERENCIA)
    barras = [
        ("Pessoas confirmadas", r["pessoas_confirmadas"], "#7a9e43"),
        ("Pessoas pendentes", r["pessoas_pendentes"], "#d9a441"),
        ("Convites recusados", r["recusados"], "#b5544a"),
        ("Tarefas feitas", r["tarefas_feitas"], "#5b7fa6"),
        ("Tarefas abertas", r["tarefas_total"] - r["tarefas_feitas"], "#9b8ec4"),
    ]
    maior = max(v for _, v, _ in barras) or 1
    linhas = []
    for i, (rotulo, valor, cor) in enumerate(barras):
        y = 70 + i * 52
        largura = round(420 * valor / maior)
        linhas.append(
            f'<text x="24" y="{y + 16}" font-size="14" fill="#4a3f30">{rotulo}</text>'
            f'<rect x="230" y="{y}" width="{largura}" height="24" rx="4" fill="{cor}"/>'
            f'<text x="{238 + largura}" y="{y + 16}" font-size="14" fill="#4a3f30">{valor}</text>')
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="360" '
        'viewBox="0 0 760 360">\n'
        '<rect width="760" height="360" fill="#fdf8ee"/>\n'
        f'<text x="24" y="38" font-size="20" font-family="Georgia,serif" fill="#4a3f30">'
        f'ARA 543 Eventos — {ev.nome}</text>\n'
        + "\n".join(linhas) + "\n"
        f'<text x="24" y="345" font-size="13" fill="#8a7a5f">Custo R$ {r["custo_total"]:,.2f} · '
        f'pago R$ {r["pago"]:,.2f} · restante R$ {r["restante"]:,.2f} · '
        f'{r["mesas_necessarias"]} mesa(s) de {LUGARES_POR_MESA}</text>\n</svg>\n'
    )


def carregar_json(texto: str) -> Evento:
    return evento_de_dict(json.loads(texto))
