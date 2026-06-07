# Complexidades documentadas por estrutura:
#
# VetorOrdenado  : busca O(log n), insercao O(n), remocao O(n)
# FilaPrioridade : enqueue O(n), dequeue O(1)
# Pilha          : push O(1), pop O(1), peek O(1)
# ListaEncadeada : insercao O(1), remocao O(n), busca O(n)


# ── Vetor ordenado por id (busca binaria) ──────────────────

class VetorOrdenado:
    def __init__(self):
        self._dados = []

    def _pos_insercao(self, id_: int) -> int:
        esq, dir_ = 0, len(self._dados)
        while esq < dir_:
            meio = (esq + dir_) // 2
            if self._dados[meio].id < id_:
                esq = meio + 1
            else:
                dir_ = meio
        return esq

    def inserir(self, obj) -> bool:
        if self.buscar(obj.id) is not None:
            return False
        self._dados.insert(self._pos_insercao(obj.id), obj)
        return True

    def buscar(self, id_: int):
        esq, dir_ = 0, len(self._dados) - 1
        while esq <= dir_:
            meio = (esq + dir_) // 2
            if self._dados[meio].id == id_:
                return self._dados[meio]
            elif self._dados[meio].id < id_:
                esq = meio + 1
            else:
                dir_ = meio - 1
        return None

    def remover(self, id_: int):
        esq, dir_ = 0, len(self._dados) - 1
        while esq <= dir_:
            meio = (esq + dir_) // 2
            if self._dados[meio].id == id_:
                return self._dados.pop(meio)
            elif self._dados[meio].id < id_:
                esq = meio + 1
            else:
                dir_ = meio - 1
        return None

    def todos(self) -> list:
        return list(self._dados)

    def __len__(self):
        return len(self._dados)


# ── Fila de prioridade ─────────────────────────────────────

class FilaPrioridade:
    def __init__(self):
        self._dados = []

    def enqueue(self, item) -> None:
        pos = len(self._dados)
        for i, d in enumerate(self._dados):
            if item.peso < d.peso:
                pos = i
                break
        self._dados.insert(pos, item)

    def dequeue(self):
        return self._dados.pop(0) if self._dados else None

    def peek(self):
        return self._dados[0] if self._dados else None

    def remover_por_id_cliente(self, id_cliente: int) -> bool:
        for i, item in enumerate(self._dados):
            if item.cliente.id == id_cliente:
                self._dados.pop(i)
                return True
        return False

    def esta_na_fila(self, id_cliente: int) -> bool:
        return any(item.cliente.id == id_cliente for item in self._dados)

    def tamanho(self) -> int:
        return len(self._dados)

    def todos(self) -> list:
        return list(self._dados)

    def __len__(self):
        return len(self._dados)


# ── Pilha (desfazer) ───────────────────────────────────────

class Pilha:
    def __init__(self):
        self._dados = []

    def push(self, valor) -> None:
        self._dados.append(valor)

    def pop(self):
        return self._dados.pop() if self._dados else None

    def peek(self):
        return self._dados[-1] if self._dados else None

    def vazia(self) -> bool:
        return not self._dados

    def __len__(self):
        return len(self._dados)


# ── Lista encadeada de clientes ativos ────────────────────

class _No:
    __slots__ = ("valor", "proximo")

    def __init__(self, valor):
        self.valor = valor
        self.proximo = None


class ListaEncadeada:
    def __init__(self):
        self._cabeca = None
        self._tamanho = 0

    def inserir(self, valor) -> None:
        no = _No(valor)
        no.proximo = self._cabeca
        self._cabeca = no
        self._tamanho += 1

    def remover(self, id_: int):
        atual = self._cabeca
        anterior = None
        while atual:
            if atual.valor.id == id_:
                if anterior:
                    anterior.proximo = atual.proximo
                else:
                    self._cabeca = atual.proximo
                self._tamanho -= 1
                return atual.valor
            anterior = atual
            atual = atual.proximo
        return None

    def buscar(self, id_: int):
        atual = self._cabeca
        while atual:
            if atual.valor.id == id_:
                return atual.valor
            atual = atual.proximo
        return None

    def todos(self) -> list:
        resultado = []
        atual = self._cabeca
        while atual:
            resultado.append(atual.valor)
            atual = atual.proximo
        return resultado

    def __len__(self):
        return self._tamanho


# ── Ordenacao ─────────────────────────────────────────────

def merge_sort(lst: list, key) -> list:
    if len(lst) <= 1:
        return lst[:]
    meio = len(lst) // 2
    esq = merge_sort(lst[:meio], key)
    dir_ = merge_sort(lst[meio:], key)
    return _merge(esq, dir_, key)


def _merge(esq: list, dir_: list, key) -> list:
    resultado = []
    i = j = 0
    while i < len(esq) and j < len(dir_):
        if key(esq[i]) <= key(dir_[j]):
            resultado.append(esq[i])
            i += 1
        else:
            resultado.append(dir_[j])
            j += 1
    resultado.extend(esq[i:])
    resultado.extend(dir_[j:])
    return resultado


def quick_sort(lst: list, key) -> list:
    if len(lst) <= 1:
        return lst[:]
    pivo = key(lst[len(lst) // 2])
    menores = [x for x in lst if key(x) < pivo]
    iguais  = [x for x in lst if key(x) == pivo]
    maiores = [x for x in lst if key(x) > pivo]
    return quick_sort(menores, key) + iguais + quick_sort(maiores, key)


# ── Recursao: soma e contagem para relatorios ─────────────

def soma_recursiva(lst: list, fn, indice: int = 0) -> float:
    if indice == len(lst):
        return 0.0
    return fn(lst[indice]) + soma_recursiva(lst, fn, indice + 1)


def contar_recursivo(lst: list, pred, indice: int = 0) -> int:
    if indice == len(lst):
        return 0
    return (1 if pred(lst[indice]) else 0) + contar_recursivo(lst, pred, indice + 1)
