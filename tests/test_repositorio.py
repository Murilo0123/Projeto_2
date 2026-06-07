import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from modelos import Cliente, Atendente
from repositorio import Repositorio

_passou = _falhou = 0


def checar(desc: str, obtido, esperado):
    global _passou, _falhou
    if obtido == esperado:
        print(f"  [OK]     {desc}")
        _passou += 1
    else:
        print(f"  [FALHOU] {desc}")
        print(f"           esperado={esperado!r}  obtido={obtido!r}")
        _falhou += 1


def montar_repo():
    r = Repositorio()
    r.cadastrar_cliente(Cliente(1, "Ana",    "999", "urgente"))
    r.cadastrar_cliente(Cliente(2, "Bruno",  "888", "normal"))
    r.cadastrar_cliente(Cliente(3, "Carla",  "777", "preferencial"))
    r.cadastrar_atendente(Atendente(10, "Dr. Silva"))
    r.cadastrar_atendente(Atendente(11, "Dra. Lima"))
    return r


def test_cadastros():
    print("\n-- Cadastros --")
    r = montar_repo()
    checar("buscar cliente 1",       r.buscar_cliente(1).nome, "Ana")
    checar("buscar cliente 99=None", r.buscar_cliente(99), None)
    checar("id duplicado=False",     r.cadastrar_cliente(Cliente(1, "X", "0", "normal")), False)
    checar("buscar atendente 10",    r.buscar_atendente(10).nome, "Dr. Silva")


def test_fila_e_prioridade():
    print("\n-- Fila e Prioridade --")
    r = montar_repo()
    r.entrar_na_fila(2)
    r.entrar_na_fila(3)
    r.entrar_na_fila(1)
    checar("fila tamanho=3",         r.fila.tamanho(), 3)
    item = r.fila.peek()
    checar("primeiro e urgente",     item.cliente.prioridade, "urgente")
    ok, _ = r.entrar_na_fila(1)
    checar("ja na fila=False",       ok, False)


def test_atendimento():
    print("\n-- Atendimento --")
    r = montar_repo()
    r.entrar_na_fila(1)
    ok, msg = r.chamar_proximo(10)
    checar("chamar proximo ok",      ok, True)
    checar("atendente ocupado",      r.buscar_atendente(10).ocupado, True)
    checar("fila vazia apos chamar", r.fila.tamanho(), 0)

    ok2, _ = r.chamar_proximo(10)
    checar("atendente ocupado=False", ok2, False)

    ok3, _ = r.chamar_proximo(11)
    checar("fila vazia=False",       ok3, False)

    id_atend = r.atendimentos[0].id
    ok4, _ = r.finalizar_atendimento(id_atend)
    checar("finalizar ok",           ok4, True)
    checar("atendente livre",        r.buscar_atendente(10).ocupado, False)
    checar("atendimento finalizado", r.atendimentos[0].finalizado, True)

    ok5, _ = r.finalizar_atendimento(id_atend)
    checar("finalizar 2x=False",     ok5, False)


def test_desfazer():
    print("\n-- Desfazer --")
    r = montar_repo()
    r.entrar_na_fila(1)
    r.chamar_proximo(10)
    id_atend = r.atendimentos[0].id
    r.finalizar_atendimento(id_atend)
    ok, _ = r.desfazer_finalizacao()
    checar("desfazer ok",            ok, True)
    checar("atendimento reaberto",   r.atendimentos[0].finalizado, False)
    ok2, _ = r.desfazer_finalizacao()
    checar("pilha vazia=False",      ok2, False)


def test_remover_cliente():
    print("\n-- Remover cliente --")
    r = montar_repo()
    r.entrar_na_fila(1)
    ok, msg = r.remover_cliente_inativo(1)
    checar("na fila=False",          ok, False)

    ok2, _ = r.remover_cliente_inativo(2)
    checar("sem atendimento ok",     ok2, True)

    ok3, _ = r.remover_cliente_inativo(99)
    checar("inexistente=False",      ok3, False)


if __name__ == "__main__":
    test_cadastros()
    test_fila_e_prioridade()
    test_atendimento()
    test_desfazer()
    test_remover_cliente()
    print(f"\n{'='*40}")
    print(f"  Resultado: {_passou} passou(ram)  |  {_falhou} falhou(ram)")
