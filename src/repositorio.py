from modelos import Cliente, Atendente, Atendimento, ItemFila, agora, diff_minutos
from estruturas import VetorOrdenado, FilaPrioridade, Pilha, ListaEncadeada


class Repositorio:
    def __init__(self):
        self.clientes: VetorOrdenado = VetorOrdenado()
        self.atendentes: VetorOrdenado = VetorOrdenado()
        self.ativos: ListaEncadeada = ListaEncadeada()
        self.fila: FilaPrioridade = FilaPrioridade()
        self.atendimentos: list[Atendimento] = []
        self.pilha_desfazer: Pilha = Pilha()
        self._prox_atendimento_id: int = 1

    # ── Clientes ──────────────────────────────────────────

    def cadastrar_cliente(self, cliente: Cliente) -> bool:
        if not self.clientes.inserir(cliente):
            return False
        self.ativos.inserir(cliente)
        return True

    def buscar_cliente(self, id_: int) -> Cliente | None:
        return self.clientes.buscar(id_)

    def remover_cliente_inativo(self, id_: int) -> tuple[bool, str]:
        if self.fila.esta_na_fila(id_):
            return False, "Cliente esta na fila de espera."
        em_aberto = any(
            a.id_cliente == id_ and not a.finalizado
            for a in self.atendimentos
        )
        if em_aberto:
            return False, "Cliente possui atendimento em aberto."
        obj = self.clientes.remover(id_)
        if obj is None:
            return False, "Cliente nao encontrado."
        self.ativos.remover(id_)
        return True, f"Cliente '{obj.nome}' removido."

    # ── Atendentes ────────────────────────────────────────

    def cadastrar_atendente(self, atendente: Atendente) -> bool:
        return self.atendentes.inserir(atendente)

    def buscar_atendente(self, id_: int) -> Atendente | None:
        return self.atendentes.buscar(id_)

    def atendente_livre(self) -> Atendente | None:
        for a in self.atendentes.todos():
            if not a.ocupado:
                return a
        return None

    # ── Fila ──────────────────────────────────────────────

    def entrar_na_fila(self, id_cliente: int) -> tuple[bool, str]:
        cliente = self.buscar_cliente(id_cliente)
        if cliente is None:
            return False, "Cliente nao encontrado."
        if self.fila.esta_na_fila(id_cliente):
            return False, "Cliente ja esta na fila."
        self.fila.enqueue(ItemFila(cliente=cliente, chegada=agora()))
        return True, f"Cliente '{cliente.nome}' entrou na fila ({cliente.prioridade})."

    # ── Atendimento ───────────────────────────────────────

    def chamar_proximo(self, id_atendente: int) -> tuple[bool, str]:
        atendente = self.buscar_atendente(id_atendente)
        if atendente is None:
            return False, "Atendente nao encontrado."
        if atendente.ocupado:
            return False, f"Atendente '{atendente.nome}' ja esta ocupado."
        item = self.fila.dequeue()
        if item is None:
            return False, "Fila de espera vazia."
        atendente.ocupado = True
        atend = Atendimento(
            id=self._prox_atendimento_id,
            id_cliente=item.cliente.id,
            id_atendente=id_atendente,
            inicio=agora(),
        )
        self._prox_atendimento_id += 1
        self.atendimentos.append(atend)
        return True, (f"Atendimento #{atend.id} iniciado: "
                      f"'{item.cliente.nome}' com '{atendente.nome}'.")

    def finalizar_atendimento(self, id_atendimento: int) -> tuple[bool, str]:
        atend = next((a for a in self.atendimentos if a.id == id_atendimento), None)
        if atend is None:
            return False, "Atendimento nao encontrado."
        if atend.finalizado:
            return False, "Atendimento ja finalizado."
        fim = agora()
        snapshot = (atend.fim, atend.duracao_min, self.buscar_atendente(atend.id_atendente).ocupado)
        atend.fim = fim
        atend.duracao_min = diff_minutos(atend.inicio, fim)
        atendente = self.buscar_atendente(atend.id_atendente)
        if atendente:
            atendente.ocupado = False
        self.pilha_desfazer.push((atend, snapshot, atendente))
        return True, f"Atendimento #{id_atendimento} finalizado. Duracao: {atend.duracao_min} min."

    def desfazer_finalizacao(self) -> tuple[bool, str]:
        item = self.pilha_desfazer.pop()
        if item is None:
            return False, "Nenhuma finalizacao para desfazer."
        atend, (fim_ant, dur_ant, ocupado_ant), atendente = item
        atend.fim = fim_ant
        atend.duracao_min = dur_ant
        if atendente:
            atendente.ocupado = ocupado_ant
        return True, f"Finalizacao do atendimento #{atend.id} desfeita."

    # ── Historico e relatorios ────────────────────────────

    def historico_cliente(self, id_cliente: int) -> list[Atendimento]:
        return [a for a in self.atendimentos if a.id_cliente == id_cliente]

    def atendimentos_finalizados(self) -> list[Atendimento]:
        return [a for a in self.atendimentos if a.finalizado]

    def atendimentos_em_aberto(self) -> list[Atendimento]:
        return [a for a in self.atendimentos if not a.finalizado]

    def alerta_espera(self, limite_min: float = 15.0) -> list[ItemFila]:
        from datetime import datetime
        alertas = []
        agora_dt = datetime.now()
        fmt = "%Y-%m-%d %H:%M:%S"
        for item in self.fila.todos():
            try:
                espera = (agora_dt - datetime.strptime(item.chegada, fmt)).total_seconds() / 60
                if espera >= limite_min:
                    alertas.append(item)
            except ValueError:
                pass
        return alertas
