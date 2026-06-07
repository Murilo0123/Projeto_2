import os

PAGINA = 10


def limpar():
    os.system("cls" if os.name == "nt" else "clear")


def pausar():
    input("\n  Pressione Enter para continuar...")


def cabecalho(titulo: str):
    print("\n" + "=" * 58)
    print(f"  {titulo}")
    print("=" * 58)


def ler(prompt: str) -> str:
    return input(f"  {prompt}: ").strip()


def ler_validado(prompt: str, fn):
    while True:
        try:
            return fn(ler(prompt))
        except ValueError as e:
            print(f"  [ERRO] {e}")


def ok(msg: str):
    print(f"\n  [OK] {msg}")


def erro(msg: str):
    print(f"\n  [ERRO] {msg}")


def info(msg: str):
    print(f"  {msg}")


def linha():
    print("  " + "-" * 54)


def tabela_clientes(clientes: list):
    if not clientes:
        info("Nenhum cliente encontrado.")
        return
    print(f"\n  {'ID':>5}  {'NOME':<22}  {'TELEFONE':<14}  {'PRIORIDADE'}")
    linha()
    for c in clientes:
        print(f"  {c.id:>5}  {c.nome:<22}  {c.telefone:<14}  {c.prioridade}")


def tabela_atendentes(atendentes: list):
    if not atendentes:
        info("Nenhum atendente encontrado.")
        return
    print(f"\n  {'ID':>5}  {'NOME':<25}  {'STATUS'}")
    linha()
    for a in atendentes:
        status = "Ocupado" if a.ocupado else "Livre"
        print(f"  {a.id:>5}  {a.nome:<25}  {status}")


def tabela_fila(itens: list):
    if not itens:
        info("Fila vazia.")
        return
    print(f"\n  {'POS':>4}  {'CLIENTE':<22}  {'PRIORIDADE':<14}  CHEGADA")
    linha()
    for i, item in enumerate(itens, 1):
        print(f"  {i:>4}  {item.cliente.nome:<22}  {item.cliente.prioridade:<14}  {item.chegada}")


def tabela_atendimentos(atendimentos: list, clientes_vet, atendentes_vet):
    if not atendimentos:
        info("Nenhum atendimento.")
        return
    print(f"\n  {'ID':>4}  {'CLIENTE':<18}  {'ATENDENTE':<18}  {'INICIO':<20}  {'DURACAO':>8}  STATUS")
    linha()
    for a in atendimentos:
        cli = clientes_vet.buscar(a.id_cliente)
        ate = atendentes_vet.buscar(a.id_atendente)
        nome_cli = cli.nome[:17] if cli else str(a.id_cliente)
        nome_ate = ate.nome[:17] if ate else str(a.id_atendente)
        dur = f"{a.duracao_min:.1f}m" if a.finalizado else "..."
        status = "Finalizado" if a.finalizado else "Em aberto"
        print(f"  {a.id:>4}  {nome_cli:<18}  {nome_ate:<18}  {a.inicio:<20}  {dur:>8}  {status}")


def paginar(itens: list, fn_exibir, *args):
    total = len(itens)
    if total == 0:
        fn_exibir([], *args)
        return
    pagina = 0
    while True:
        inicio = pagina * PAGINA
        fim = min(inicio + PAGINA, total)
        fn_exibir(itens[inicio:fim], *args)
        print(f"\n  Exibindo {inicio + 1}-{fim} de {total}.")
        if total <= PAGINA:
            break
        cmd = ler("P=proxima  A=anterior  Enter=sair").upper()
        if cmd == "P" and fim < total:
            pagina += 1
        elif cmd == "A" and pagina > 0:
            pagina -= 1
        else:
            break
