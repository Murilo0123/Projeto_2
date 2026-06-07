# Projeto 2 — Sistema de Atendimento e Análise

Sistema de gerenciamento de atendimentos para clínicas ou centrais de atendimento,
com fila de prioridade, histórico, desfazer e relatórios em CSV.

---

## Como executar

**Requisitos:** Python 3.10+

```bash
git clone <url-do-repositorio>
cd projeto2
python main.py
```

Para rodar os testes:

```bash
python tests/test_estruturas.py
python tests/test_repositorio.py
```

---

## Estrutura de arquivos

```
projeto2/
├── main.py               # Menu principal e fluxo
├── requirements.txt
├── src/
│   ├── modelos.py        # Dataclasses e validações
│   ├── estruturas.py     # Todas as estruturas de dados
│   ├── repositorio.py    # Regras de negócio
│   ├── relatorios.py     # Relatórios e exportação CSV
│   ├── arquivos.py       # Persistência JSON e logs
│   └── ui.py             # Helpers de terminal e tabelas
├── tests/
│   ├── test_estruturas.py
│   └── test_repositorio.py
├── data/
│   └── dados.json        # Dados persistidos
├── logs/
│   └── sistema.log       # Log de operações
└── relatorios/           # CSVs exportados
```

---

## Funcionalidades

| # | Operação |
|---|---|
| 1 | Cadastrar / buscar / listar / remover clientes |
| 2 | Cadastrar / listar atendentes |
| 3 | Entrada na fila (prioridade automática) |
| 4 | Ver fila com alertas de espera alta |
| 5 | Chamar próximo (respeita urgente > preferencial > normal) |
| 6 | Finalizar atendimento com registro de duração |
| 7 | Desfazer última finalização (pilha) |
| 8 | Histórico de atendimentos por cliente |
| 9 | Remover cliente inativo (lista encadeada) |
| 10 | Resumo geral com tempo médio (recursão) |
| 11 | Top 5 clientes mais atendidos |
| 12 | Filtrar atendimentos por data |
| 13 | Exportar relatórios em CSV |

---

## Estruturas de dados e complexidade

### VetorOrdenado (clientes e atendentes)
- Mantido ordenado por `id` após cada inserção.
- **Busca binária O(log n)** — operação mais frequente.
- Inserção e remoção O(n) por shift, aceitável pois ocorrem com menor frequência.

### FilaPrioridade (fila de espera)
- Enqueue O(n) — insere na posição correta por peso de prioridade.
- Dequeue O(1) — sempre remove do início (maior prioridade).
- Mantém ordem de chegada dentro de mesma prioridade (estável).

### Pilha (desfazer)
- Push/Pop/Peek O(1).
- Armazena snapshots dos atendimentos finalizados.

### ListaEncadeada (clientes ativos)
- Inserção O(1) no início.
- Remoção O(n) por busca linear — aceitável para lista de ativos.
- Escolhida para exercitar ponteiros explícitos conforme requisito.

### Ordenação
- **merge_sort** — usado em relatórios (O(n log n), estável).
- **quick_sort** — usado no top clientes (O(n log n) médio).

### Recursão
- `soma_recursiva` e `contar_recursivo` — usados nos relatórios de resumo.

---

## Regras de negócio

- Prioridade: urgente > preferencial > normal; ordem de chegada desempata.
- Atendente só atende um cliente por vez.
- Não é possível finalizar atendimento já finalizado.
- Não é possível remover cliente com atendimento em aberto ou na fila.
- Preço, quantidade e IDs devem ser positivos.

---

## Exemplo de uso

```
  [1] Clientes
  [2] Atendentes
  [3] Fila e Atendimento
  [4] Relatorios
  [0] Sair
```

Dentro de **Fila e Atendimento**:
1. Clientes entram na fila → ordenados automaticamente por prioridade.
2. Atendente disponível chama o próximo → atendimento iniciado.
3. Atendimento finalizado → duração registrada, atendente liberado.
4. Desfazer reverte a última finalização.

---

## Dados de exemplo

`data/dados.json` contém 5 clientes, 2 atendentes e 5 atendimentos
(4 finalizados, 1 em aberto) para demonstração imediata.
