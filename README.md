# ARA 543 · Eventos

![Demonstração do ARA 543](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo do ARA 543: convite com selo de cera">

**O convite, a lista de presença e a conta da festa — na sua máquina, sem nuvem.**

O ARA 543 é o agente de domínio de **eventos** da família ARA: festas, listas
de presença (RSVP), fornecedores, orçamento, mesas e tarefas com prazo.
Tudo local e privado, só com a biblioteca padrão do Python — nenhum dado de
convidado sai do seu computador, e nada aqui finge integração com site de
ingressos ou rede social: é a sua cópia de trabalho, honesta e editável.

![Interface: convite com lista de presença](assets/print.png)

## O que ele faz

- **Lista de presença de verdade**: confirmado / pendente / recusado, com
  acompanhantes contados como pessoas (não só convites).
- **Mesas automáticas**: distribui os confirmados em mesas de 8 mantendo cada
  grupo (convidado + acompanhantes) junto, e avisa quantas mesas a mais se
  todos os pendentes confirmarem.
- **Fornecedores e orçamento**: custo, pago, restante, contrato assinado ou
  não, saldo do orçamento e custo por pessoa confirmada.
- **Tarefas com prazo** em dias antes do evento, com alerta quando o prazo
  chega e a tarefa segue aberta.
- **Alertas práticos**: orçamento estourado, fornecedor sem contrato, nada
  pago ainda, convites sem resposta perto da data.

## Exemplo real (a demo)

```console
$ ./bin/ara543 demo
Aniversário da Lia — 30 anos
  2026-12-20 · Salão Girassol, Rua das Hortênsias, 120 · faltam 5 dias (referência 2026-12-15)
  convites 18: 12 confirmados (19 pessoas), 4 pendentes (6 pessoas), 2 recusados
  taxa de resposta 77.8% · mesas de 8: 3 (se todos confirmarem: 4)
  fornecedores: custo R$ 8.650,00, pago R$ 3.900,00, restante R$ 4.750,00
  orçamento R$ 8.000,00 · saldo R$ -650,00
  custo por pessoa confirmada: R$ 455,26
  tarefas 5/8 (62.5%)
  Mesa 1 (8 pessoas): Ana Beatriz, Carlos Mota, Dona Rita, Felipe Prado
  ...
  ⚠ orçamento estourado em R$ 650.00
  ⚠ fornecedor sem contrato: DJ Rafa Som (som e iluminação)
```

![Gráfico gerado pelo próprio código](assets/grafico.svg)

## Como rodar

Requer Python 3.10+ (sem nenhuma dependência para instalar).

```console
./bin/ara543 demo                                  # demonstração determinística
./bin/ara543 analisar exemplo/aniversario-da-lia.json
./bin/ara543 convidados exemplo/convidados.csv     # lista de presença em CSV
./bin/ara543 grafico                               # regenera assets/grafico.svg
./bin/ara543 serve                                 # interface web local
```

## Interface web

`./bin/ara543 serve` sobe em **http://127.0.0.1:5430/** (só localhost): um
convite de papel creme com borda dourada e selo de cera, a lista de presença
marcada à mão (✓ confirmado, ? pendente, ✗ recusado), a tabela de
fornecedores e os alertas. Dá para acrescentar convidado pelo formulário —
o resumo (pessoas, mesas, restante) recalcula na hora pela API local.

## API JSON (local)

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara543", "porta": 5430}` |
| `GET /api/demo` | evento da demo + resumo calculado + mesas |
| `POST /api/analisar` | recebe um evento em JSON e devolve o mesmo resumo |

O formato do evento está em [`exemplo/aniversario-da-lia.json`](exemplo/aniversario-da-lia.json)
e a lista em CSV em [`exemplo/convidados.csv`](exemplo/convidados.csv)
(`nome,status,acompanhantes,mesa`).

## Testes

```console
make test    # 11 testes: núcleo, CSV, mesas, CLI e servidor
make check   # testes + demo + gráfico conferido byte a byte
```

## Privacidade

Local e privado por desenho: sem conta, sem nuvem, sem telemetria, sem CDN.
O servidor escuta só em `127.0.0.1`. A lista de convidados é sua — trate-a
com o carinho (e o sigilo) que ela merece.

## Licença

MIT © 2026 allyxzs. Veja [LICENSE](LICENSE).
