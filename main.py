import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from modelos import (Cliente, Atendente, validar_id, validar_texto,
                     validar_telefone, validar_prioridade, PRIORIDADES)
from repositorio import Repositorio
from relatorios import (tempo_medio, top_clientes, filtrar_por_data,
                        exportar_atendimentos, exportar_clientes, resumo_atendimentos)
from arquivos import salvar, carregar, log
from ui import (limpar, pausar, cabecalho, ler, ler_validado, ok, erro, info,
                linha, tabela_clientes, tabela_atendentes, tabela_fila,
                tabela_atendimentos, paginar)

repo = Repositorio()


# ── Clientes ──────────────────────────────────────────────

def op_cadastrar_cliente():
    cabecalho("CADASTRAR CLIENTE")
    id_      = ler_validado("ID", validar_id)
    nome     = ler_validado("Nome", lambda v: validar_texto(v, "Nome"))
    telefone = ler_validado("Telefone", validar_telefone)
    print(f"  Prioridades: {', '.join(PRIORIDADES)}")
    prior    = ler_validado("Prioridade", validar_prioridade)
    cliente  = Cliente(id_, nome, telefone, prior)
    if repo.cadastrar_cliente(cliente):
        salvar(repo)
        log("CADASTRO_CLIENTE", f"id={id_} nome={nome}")
        ok(f"Cliente '{nome}' cadastrado.")
    else:
        erro(f"ID {id_} ja existe.")
    pausar()


def op_listar_clientes():
    cabecalho("CLIENTES CADASTRADOS")
    paginar(repo.clientes.todos(), tabela_clientes)
    pausar()


def op_buscar_cliente():
    cabecalho("BUSCAR CLIENTE  [O(log n)]")
    id_ = ler_validado("ID do cliente", validar_id)
    c = repo.buscar_cliente(id_)
    if c:
        tabela_clientes([c])
    else:
        erro("Cliente nao encontrado.")
    pausar()


def op_remover_cliente():
    cabecalho("REMOVER CLIENTE INATIVO")
    id_ = ler_validado("ID do cliente", validar_id)
    ok_, msg = repo.remover_cliente_inativo(id_)
    (ok if ok_ else erro)(msg)
    if ok_:
        salvar(repo)
        log("REMOCAO_CLIENTE", f"id={id_}")
    pausar()


# ── Atendentes ────────────────────────────────────────────

def op_cadastrar_atendente():
    cabecalho("CADASTRAR ATENDENTE")
    id_   = ler_validado("ID", validar_id)
    nome  = ler_validado("Nome", lambda v: validar_texto(v, "Nome"))
    atend = Atendente(id_, nome)
    if repo.cadastrar_atendente(atend):
        salvar(repo)
        log("CADASTRO_ATENDENTE", f"id={id_} nome={nome}")
        ok(f"Atendente '{nome}' cadastrado.")
    else:
        erro(f"ID {id_} ja existe.")
    pausar()


def op_listar_atendentes():
    cabecalho("ATENDENTES")
    tabela_atendentes(repo.atendentes.todos())
    pausar()


# ── Fila ──────────────────────────────────────────────────

def op_entrar_fila():
    cabecalho("ENTRADA NA FILA")
    id_ = ler_validado("ID do cliente", validar_id)
    ok_, msg = repo.entrar_na_fila(id_)
    (ok if ok_ else erro)(msg)
    if ok_:
        salvar(repo)
        log("ENTRADA_FILA", f"id_cliente={id_}")
    pausar()


def op_ver_fila():
    cabecalho("FILA DE ESPERA")
    tabela_fila(repo.fila.todos())
    alertas = repo.alerta_espera()
    if alertas:
        print(f"\n  [ALERTA] {len(alertas)} cliente(s) esperando ha mais de 15 min:")
        for item in alertas:
            info(f"  -> {item.cliente.nome} (chegou: {item.chegada})")
    pausar()


# ── Atendimento ───────────────────────────────────────────

def op_chamar_proximo():
    cabecalho("CHAMAR PROXIMO")
    tabela_atendentes(repo.atendentes.todos())
    id_ = ler_validado("ID do atendente", validar_id)
    ok_, msg = repo.chamar_proximo(id_)
    (ok if ok_ else erro)(msg)
    if ok_:
        salvar(repo)
        log("CHAMADA", msg)
    pausar()


def op_finalizar():
    cabecalho("FINALIZAR ATENDIMENTO")
    abertos = repo.atendimentos_em_aberto()
    if not abertos:
        erro("Nenhum atendimento em aberto.")
        pausar()
        return
    tabela_atendimentos(abertos, repo.clientes, repo.atendentes)
    id_ = ler_validado("ID do atendimento", validar_id)
    ok_, msg = repo.finalizar_atendimento(id_)
    (ok if ok_ else erro)(msg)
    if ok_:
        salvar(repo)
        log("FINALIZACAO", f"id={id_}")
    pausar()


def op_desfazer():
    cabecalho("DESFAZER ULTIMA FINALIZACAO")
    ok_, msg = repo.desfazer_finalizacao()
    (ok if ok_ else erro)(msg)
    if ok_:
        salvar(repo)
        log("DESFAZER", msg)
    pausar()


def op_historico_cliente():
    cabecalho("HISTORICO DO CLIENTE")
    id_ = ler_validado("ID do cliente", validar_id)
    c = repo.buscar_cliente(id_)
    if c is None:
        erro("Cliente nao encontrado.")
        pausar()
        return
    hist = repo.historico_cliente(id_)
    info(f"Historico de '{c.nome}': {len(hist)} atendimento(s)")
    tabela_atendimentos(hist, repo.clientes, repo.atendentes)
    pausar()


# ── Relatorios ────────────────────────────────────────────

def op_resumo():
    cabecalho("RESUMO GERAL")
    r = resumo_atendimentos(repo.atendimentos)
    info(f"Total de atendimentos : {r['total']}")
    info(f"Finalizados           : {r['finalizados']}")
    info(f"Em aberto             : {r['em_aberto']}")
    info(f"Tempo medio           : {r['tempo_medio_min']} min")
    info(f"Clientes cadastrados  : {len(repo.clientes)}")
    info(f"Na fila agora         : {repo.fila.tamanho()}")
    pausar()


def op_top_clientes():
    cabecalho("TOP 5 CLIENTES MAIS ATENDIDOS")
    tops = top_clientes(repo.atendimentos, repo.clientes)
    if not tops:
        info("Sem dados.")
    for i, (nome, total) in enumerate(tops, 1):
        info(f"  {i}. {nome:<25}  {total} atendimento(s)")
    pausar()


def op_filtro_data():
    cabecalho("FILTRAR ATENDIMENTOS POR DATA")
    data_ini = ler("Data inicial (AAAA-MM-DD)")
    data_fim = ler("Data final   (AAAA-MM-DD)")
    resultados = filtrar_por_data(repo.atendimentos, data_ini, data_fim)
    info(f"{len(resultados)} atendimento(s) no periodo.")
    tabela_atendimentos(resultados, repo.clientes, repo.atendentes)
    pausar()


def op_exportar():
    cabecalho("EXPORTAR RELATORIOS CSV")
    caminho_a = exportar_atendimentos(repo.atendimentos, repo.clientes, repo.atendentes)
    caminho_c = exportar_clientes(repo.clientes)
    ok(f"Atendimentos: {caminho_a}")
    ok(f"Clientes    : {caminho_c}")
    log("EXPORTACAO_CSV", caminho_a)
    pausar()


def op_listar_atendimentos():
    cabecalho("TODOS OS ATENDIMENTOS")
    paginar(repo.atendimentos, tabela_atendimentos, repo.clientes, repo.atendentes)
    pausar()


# ── Menu ──────────────────────────────────────────────────

MENUS = {
    "1": ("Clientes", [
        ("Cadastrar cliente",              op_cadastrar_cliente),
        ("Buscar por ID  [O(log n)]",      op_buscar_cliente),
        ("Listar todos",                   op_listar_clientes),
        ("Remover cliente inativo",        op_remover_cliente),
        ("Voltar",                         None),
    ]),
    "2": ("Atendentes", [
        ("Cadastrar atendente",            op_cadastrar_atendente),
        ("Listar atendentes",              op_listar_atendentes),
        ("Voltar",                         None),
    ]),
    "3": ("Fila e Atendimento", [
        ("Entrar na fila",                 op_entrar_fila),
        ("Ver fila de espera",             op_ver_fila),
        ("Chamar proximo",                 op_chamar_proximo),
        ("Finalizar atendimento",          op_finalizar),
        ("Desfazer ultima finalizacao",    op_desfazer),
        ("Historico de cliente",           op_historico_cliente),
        ("Listar todos atendimentos",      op_listar_atendimentos),
        ("Voltar",                         None),
    ]),
    "4": ("Relatorios", [
        ("Resumo geral",                   op_resumo),
        ("Top 5 clientes",                 op_top_clientes),
        ("Filtrar por data",               op_filtro_data),
        ("Exportar CSV",                   op_exportar),
        ("Voltar",                         None),
    ]),
}


def submenu(titulo: str, opcoes: list):
    while True:
        limpar()
        cabecalho(titulo)
        for i, (label, _) in enumerate(opcoes, 1):
            print(f"  [{i}] {label}")
        print()
        raw = ler("Opcao")
        try:
            n = int(raw)
            if not 1 <= n <= len(opcoes):
                raise ValueError
        except ValueError:
            continue
        label, fn = opcoes[n - 1]
        if fn is None:
            return
        fn()


def menu_principal():
    while True:
        limpar()
        cabecalho("SISTEMA DE ATENDIMENTO")
        info(f"Clientes: {len(repo.clientes)}  |  "
             f"Na fila: {repo.fila.tamanho()}  |  "
             f"Em atendimento: {len(repo.atendimentos_em_aberto())}")
        print()
        for k, (titulo, _) in MENUS.items():
            print(f"  [{k}] {titulo}")
        print(f"  [0] Sair")
        print()
        raw = ler("Opcao")
        if raw == "0":
            print("\n  Encerrando. Ate logo!")
            sys.exit(0)
        if raw in MENUS:
            titulo, opcoes = MENUS[raw]
            submenu(titulo, opcoes)


if __name__ == "__main__":
    carregar(repo)
    log("INICIO", f"{len(repo.clientes)} clientes, {len(repo.atendimentos)} atendimentos")
    menu_principal()
