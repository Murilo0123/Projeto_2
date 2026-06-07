from dataclasses import dataclass, field
from datetime import datetime


PRIORIDADES = {"normal": 2, "preferencial": 1, "urgente": 0}


@dataclass
class Cliente:
    id: int
    nome: str
    telefone: str
    prioridade: str = "normal"

    def to_dict(self) -> dict:
        return {"id": self.id, "nome": self.nome,
                "telefone": self.telefone, "prioridade": self.prioridade}

    @staticmethod
    def from_dict(d: dict) -> "Cliente":
        return Cliente(int(d["id"]), d["nome"], d["telefone"], d.get("prioridade", "normal"))


@dataclass
class Atendente:
    id: int
    nome: str
    ocupado: bool = False

    def to_dict(self) -> dict:
        return {"id": self.id, "nome": self.nome, "ocupado": self.ocupado}

    @staticmethod
    def from_dict(d: dict) -> "Atendente":
        return Atendente(int(d["id"]), d["nome"], bool(d.get("ocupado", False)))


@dataclass
class Atendimento:
    id: int
    id_cliente: int
    id_atendente: int
    inicio: str
    fim: str = ""
    duracao_min: float = 0.0

    def to_dict(self) -> dict:
        return {"id": self.id, "id_cliente": self.id_cliente,
                "id_atendente": self.id_atendente, "inicio": self.inicio,
                "fim": self.fim, "duracao_min": self.duracao_min}

    @staticmethod
    def from_dict(d: dict) -> "Atendimento":
        return Atendimento(int(d["id"]), int(d["id_cliente"]),
                           int(d["id_atendente"]), d["inicio"],
                           d.get("fim", ""), float(d.get("duracao_min", 0)))

    @property
    def finalizado(self) -> bool:
        return bool(self.fim)


@dataclass
class ItemFila:
    cliente: Cliente
    chegada: str
    peso: int = field(init=False)

    def __post_init__(self):
        self.peso = PRIORIDADES.get(self.cliente.prioridade, 99)


def validar_id(v: str) -> int:
    try:
        n = int(v)
        if n <= 0:
            raise ValueError
        return n
    except ValueError:
        raise ValueError("ID deve ser inteiro positivo.")


def validar_texto(v: str, campo: str) -> str:
    s = v.strip()
    if not s:
        raise ValueError(f"{campo} nao pode ser vazio.")
    return s


def validar_telefone(v: str) -> str:
    s = v.strip()
    digitos = [c for c in s if c.isdigit()]
    if len(digitos) < 8:
        raise ValueError("Telefone deve ter ao menos 8 digitos.")
    return s


def validar_prioridade(v: str) -> str:
    s = v.strip().lower()
    if s not in PRIORIDADES:
        raise ValueError(f"Prioridade deve ser: {', '.join(PRIORIDADES)}.")
    return s


def agora() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def diff_minutos(inicio: str, fim: str) -> float:
    fmt = "%Y-%m-%d %H:%M:%S"
    try:
        delta = datetime.strptime(fim, fmt) - datetime.strptime(inicio, fmt)
        return round(delta.total_seconds() / 60, 2)
    except ValueError:
        return 0.0
