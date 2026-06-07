import json
import os
from datetime import datetime
from modelos import Cliente, Atendente, Atendimento

BASE = os.path.join(os.path.dirname(__file__), "..")
DADOS = os.path.join(BASE, "data", "dados.json")
LOG   = os.path.join(BASE, "logs", "sistema.log")


def _ler_json() -> dict:
    if not os.path.exists(DADOS):
        return {}
    with open(DADOS, encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def _gravar_json(dados: dict) -> None:
    os.makedirs(os.path.dirname(DADOS), exist_ok=True)
    with open(DADOS, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


def salvar(repo) -> None:
    _gravar_json({
        "clientes":    [c.to_dict() for c in repo.clientes.todos()],
        "atendentes":  [a.to_dict() for a in repo.atendentes.todos()],
        "atendimentos": [a.to_dict() for a in repo.atendimentos],
        "prox_id":     repo._prox_atendimento_id,
    })


def carregar(repo) -> None:
    dados = _ler_json()
    for d in dados.get("clientes", []):
        repo.cadastrar_cliente(Cliente.from_dict(d))
    for d in dados.get("atendentes", []):
        repo.cadastrar_atendente(Atendente.from_dict(d))
    for d in dados.get("atendimentos", []):
        repo.atendimentos.append(Atendimento.from_dict(d))
    repo._prox_atendimento_id = dados.get("prox_id", 1)


def log(operacao: str, detalhe: str = "") -> None:
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linha = f"[{agora}] {operacao}"
    if detalhe:
        linha += f" | {detalhe}"
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(linha + "\n")
