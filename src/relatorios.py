import csv
import os
from datetime import datetime
from estruturas import merge_sort, quick_sort, soma_recursiva, contar_recursivo

RELATORIOS_DIR = os.path.join(os.path.dirname(__file__), "..", "relatorios")


def _garantir_dir():
    os.makedirs(RELATORIOS_DIR, exist_ok=True)


def tempo_medio(atendimentos: list) -> float:
    finalizados = [a for a in atendimentos if a.finalizado and a.duracao_min > 0]
    if not finalizados:
        return 0.0
    total = soma_recursiva(finalizados, lambda a: a.duracao_min)
    return round(total / len(finalizados), 2)


def top_clientes(atendimentos: list, clientes_vet, n: int = 5) -> list[tuple]:
    contagem: dict[int, int] = {}
    for a in atendimentos:
        contagem[a.id_cliente] = contagem.get(a.id_cliente, 0) + 1
    ordenado = quick_sort(list(contagem.items()), key=lambda x: -x[1])
    resultado = []
    for id_c, total in ordenado[:n]:
        cliente = clientes_vet.buscar(id_c)
        nome = cliente.nome if cliente else f"ID {id_c}"
        resultado.append((nome, total))
    return resultado


def filtrar_por_data(atendimentos: list, data_ini: str, data_fim: str) -> list:
    fmt = "%Y-%m-%d"
    try:
        ini = datetime.strptime(data_ini, fmt)
        fim = datetime.strptime(data_fim, fmt)
    except ValueError:
        return []
    resultado = []
    for a in atendimentos:
        try:
            dt = datetime.strptime(a.inicio[:10], fmt)
            if ini <= dt <= fim:
                resultado.append(a)
        except ValueError:
            pass
    return resultado


def exportar_atendimentos(atendimentos: list, clientes_vet, atendentes_vet,
                          nome_arquivo: str = "") -> str:
    _garantir_dir()
    if not nome_arquivo:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        nome_arquivo = f"atendimentos_{ts}.csv"
    caminho = os.path.join(RELATORIOS_DIR, nome_arquivo)
    ordenados = merge_sort(atendimentos, key=lambda a: a.inicio)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Cliente", "Atendente", "Inicio", "Fim", "Duracao (min)", "Status"])
        for a in ordenados:
            cli = clientes_vet.buscar(a.id_cliente)
            ate = atendentes_vet.buscar(a.id_atendente)
            writer.writerow([
                a.id,
                cli.nome if cli else a.id_cliente,
                ate.nome if ate else a.id_atendente,
                a.inicio, a.fim, a.duracao_min,
                "Finalizado" if a.finalizado else "Em aberto",
            ])
    return caminho


def exportar_clientes(clientes_vet, nome_arquivo: str = "") -> str:
    _garantir_dir()
    if not nome_arquivo:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        nome_arquivo = f"clientes_{ts}.csv"
    caminho = os.path.join(RELATORIOS_DIR, nome_arquivo)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Nome", "Telefone", "Prioridade"])
        for c in clientes_vet.todos():
            writer.writerow([c.id, c.nome, c.telefone, c.prioridade])
    return caminho


def resumo_atendimentos(atendimentos: list) -> dict:
    finalizados = contar_recursivo(atendimentos, lambda a: a.finalizado)
    em_aberto   = contar_recursivo(atendimentos, lambda a: not a.finalizado)
    return {
        "total": len(atendimentos),
        "finalizados": finalizados,
        "em_aberto": em_aberto,
        "tempo_medio_min": tempo_medio(atendimentos),
    }
