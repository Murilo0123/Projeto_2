import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from estruturas import VetorOrdenado, FilaPrioridade, Pilha, ListaEncadeada, merge_sort, soma_recursiva, contar_recursivo
from modelos import Cliente, ItemFila, Atendimento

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


def test_vetor_ordenado():
    print("\n-- VetorOrdenado --")
    v = VetorOrdenado()
    c1 = Cliente(3, "Carlos", "999", "normal")
    c2 = Cliente(1, "Ana",    "888", "urgente")
    c3 = Cliente(2, "Bruno",  "777", "normal")

    checar("inserir retorna True",  v.inserir(c1), True)
    checar("inserir retorna True",  v.inserir(c2), True)
    checar("inserir retorna True",  v.inserir(c3), True)
    checar("duplicado retorna False", v.inserir(Cliente(2, "X", "0", "normal")), False)
    checar("tamanho=3",             len(v), 3)

    ids = [c.id for c in v.todos()]
    checar("ordenado por id",       ids, [1, 2, 3])

    checar("buscar(1) encontra Ana", v.buscar(1).nome, "Ana")
    checar("buscar(99) retorna None", v.buscar(99), None)

    removido = v.remover(2)
    checar("remover(2) retorna Bruno", removido.nome, "Bruno")
    checar("tamanho apos remocao",  len(v), 2)
    checar("remover(99) retorna None", v.remover(99), None)


def test_fila_prioridade():
    print("\n-- FilaPrioridade --")
    f = FilaPrioridade()
    urg = Cliente(1, "Urgente", "0", "urgente")
    nor = Cliente(2, "Normal",  "0", "normal")
    pre = Cliente(3, "Prefer",  "0", "preferencial")

    f.enqueue(ItemFila(cliente=nor, chegada="2024-01-01 10:00:00"))
    f.enqueue(ItemFila(cliente=pre, chegada="2024-01-01 10:01:00"))
    f.enqueue(ItemFila(cliente=urg, chegada="2024-01-01 10:02:00"))

    checar("tamanho=3",             f.tamanho(), 3)
    item = f.dequeue()
    checar("primeiro e urgente",    item.cliente.prioridade, "urgente")
    item = f.dequeue()
    checar("segundo e preferencial", item.cliente.prioridade, "preferencial")
    item = f.dequeue()
    checar("terceiro e normal",     item.cliente.prioridade, "normal")
    checar("dequeue vazia=None",    f.dequeue(), None)


def test_pilha():
    print("\n-- Pilha --")
    p = Pilha()
    checar("vazia=True",            p.vazia(), True)
    checar("pop vazia=None",        p.pop(), None)
    p.push("A")
    p.push("B")
    p.push("C")
    checar("peek=C",                p.peek(), "C")
    checar("pop=C",                 p.pop(), "C")
    checar("pop=B",                 p.pop(), "B")
    checar("tamanho=1",             len(p), 1)


def test_lista_encadeada():
    print("\n-- ListaEncadeada --")
    l = ListaEncadeada()
    c1 = Cliente(1, "A", "0", "normal")
    c2 = Cliente(2, "B", "0", "normal")
    l.inserir(c1)
    l.inserir(c2)
    checar("tamanho=2",             len(l), 2)
    checar("buscar(1).nome=A",      l.buscar(1).nome, "A")
    checar("buscar(99)=None",       l.buscar(99), None)
    rem = l.remover(1)
    checar("remover(1).nome=A",     rem.nome, "A")
    checar("tamanho apos remocao",  len(l), 1)
    checar("remover(99)=None",      l.remover(99), None)


def test_merge_sort():
    print("\n-- merge_sort --")
    itens = [3, 1, 4, 1, 5, 9, 2, 6]
    res = merge_sort(itens, key=lambda x: x)
    checar("ordenado crescente",    res, [1, 1, 2, 3, 4, 5, 6, 9])
    checar("original intacto",      itens, [3, 1, 4, 1, 5, 9, 2, 6])


def test_recursao():
    print("\n-- Recursao --")
    lst = [1.0, 2.0, 3.0, 4.0]
    checar("soma_recursiva",        soma_recursiva(lst, lambda x: x), 10.0)
    checar("contar pares",          contar_recursivo(lst, lambda x: x % 2 == 0), 2)
    checar("soma vazia",            soma_recursiva([], lambda x: x), 0.0)


if __name__ == "__main__":
    test_vetor_ordenado()
    test_fila_prioridade()
    test_pilha()
    test_lista_encadeada()
    test_merge_sort()
    test_recursao()
    print(f"\n{'='*40}")
    print(f"  Resultado: {_passou} passou(ram)  |  {_falhou} falhou(ram)")
